import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from analytics_catalog import select
from flow_tools import compare, normalize_document, read_document, summarize
from generate_demo_flow import generate
from resolve_task import load_catalog, resolve


class TaskRoutingTests(unittest.TestCase):
    def test_routes_imports_and_subflow_integrity_to_package_procedure(self):
        for query in ['Importar export completo com subfluxos', 'Restaurar subflows ausentes']:
            with self.subTest(query=query):
                self.assertEqual(resolve(query)[0]['id'], 'builder.import')
    def test_routes_distinct_meanings_of_publish(self):
        for query, expected in [
            ('Publique o fluxo do bot X', 'builder.publish'),
            ('Publique o modelo de intenções', 'ai.manage'),
            ('Publique o WhatsApp Flow', 'whatsapp.flows'),
        ]:
            with self.subTest(query=query):
                self.assertEqual(resolve(query)[0]['id'], expected)

    def test_routes_reports_without_confusing_campaign_send(self):
        for query, expected in [
            ('Analise o relatório personalizado de conversão', 'analytics.custom'),
            ('Relatório de mensagens ativas por dia', 'analytics.active'),
            ('Quero um relatório de TMA e produtividade', 'desk.reports'),
            ('Faça a extração no gerenciador de relatórios', 'analytics.exports'),
        ]:
            with self.subTest(query=query):
                self.assertEqual(resolve(query)[0]['id'], expected)

    def test_specific_domain_wins_over_generic_creation(self):
        self.assertEqual(resolve('Crie o chatbot baseado no Figma')[0]['id'], 'figma.journey')
        self.assertEqual(resolve('Quero alterar o horário de uma fila')[0]['id'], 'desk.manage')

    def test_unknown_does_not_invent_operation(self):
        self.assertEqual(resolve('Capacidade desconhecida zqxv'), [])

    def test_catalog_has_resolvable_evidence_and_effect(self):
        ops = load_catalog()
        self.assertEqual(len({op['id'] for op in ops}), len(ops))
        for op in ops:
            with self.subTest(operation=op['id']):
                self.assertTrue((ROOT / '.agents/skills' / op['skill'] / 'SKILL.md').is_file())
                self.assertNotIn('bbuilder', op['skill'])
                self.assertTrue(op['effect'] and op['coverage'] and op['verify'])
                for path in op['references']:
                    self.assertTrue((ROOT / path).is_file(), path)


class AnalyticsRecipeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / 'knowledge/observations/analytics-by-tab.json').read_text(encoding='utf-8'))

    def test_only_requested_metric_is_selected(self):
        result = select(self.data, 'overview', 'active-messages', True)
        self.assertGreater(result['count'], 0)
        self.assertTrue(all('active-messages' in op['uri'] for op in result['operations']))
        self.assertTrue(all(op['method'] == 'get' for op in result['operations']))
        self.assertTrue(all('response_shape' in op for op in result['operations']))
        self.assertNotIn('request_shape', select(self.data, 'overview')['operations'][0])

    def test_uncaptured_new_ui_is_gap_not_zero_report(self):
        result = select(self.data, 'activeMessages', 'nonexistent-resource')
        self.assertEqual(result['count'], 0)
        self.assertIn('gap', result)
        self.assertIn('empty_means', result)

    def test_manager_exposes_implicit_write(self):
        result = select(self.data, 'dataExtractor')
        self.assertIn('side_effect', result)
        self.assertTrue(any(op['effect'] == 'mutation-observed' and op['method'] == 'set' for op in result['operations']))


class FlowInspectionTests(unittest.TestCase):
    def test_export_and_pure_map_preserve_full_documents(self):
        doc = generate()
        self.assertIs(normalize_document(doc), doc)
        self.assertIs(normalize_document(doc['flow'])['flow'], doc['flow'])
        self.assertIn('configuration', normalize_document(doc))
        with self.assertRaises(ValueError):
            normalize_document({'settings': {'flow': {'states': []}}})

    def test_summary_preserves_structure_without_payloads(self):
        doc = generate()
        doc['configuration']['privateConfig'] = 'CONFIG_SECRET'
        doc['flow']['script2']['$enteringCustomActions'][0]['settings']['source'] = 'SCRIPT_SECRET'
        summary = summarize(doc)
        text = json.dumps(summary)
        self.assertNotIn('SCRIPT_SECRET', text)
        self.assertNotIn('CONFIG_SECRET', text)
        self.assertEqual(summary['blocks_total'], 7)
        self.assertEqual(len(summarize(doc, 'script2')['states']), 1)
        with self.assertRaises(ValueError):
            summarize(doc, 'unknown')

    def test_diff_detects_non_flow_documents_and_order_changes(self):
        before = generate()
        after = copy.deepcopy(before)
        after['configuration']['extra'] = 'NEW_SECRET'
        after['flow']['welcome']['$conditionOutputs'].reverse()
        result = compare(before, after)
        self.assertFalse(result['equal'])
        self.assertTrue(result['other_documents']['configuration']['changed'])
        self.assertIn('$conditionOutputs', result['states']['changed']['welcome'])
        self.assertNotIn('NEW_SECRET', json.dumps(result))

    def test_key_order_is_not_change_and_missing_document_is_explicit(self):
        before = generate()
        after = {k: v for k, v in reversed(list(before.items()))}
        self.assertTrue(compare(before, after)['equal'])
        del after['configuration']
        self.assertEqual(compare(before, after)['other_documents']['configuration']['presence'], 'only-before')

    def test_dynamic_and_broken_links_remain_visible(self):
        doc = generate()
        doc['flow']['structure']['$defaultOutput']['stateId'] = '{{nextState}}'
        doc['flow']['script2']['$defaultOutput']['stateId'] = 'missing'
        dynamic = summarize(doc, 'structure')['states'][0]['outputs'][-1]
        broken = summarize(doc, 'script2')['states'][0]['outputs'][-1]
        self.assertTrue(dynamic['dynamic'])
        self.assertFalse(broken['exists_locally'])

    def test_read_keeps_source_bytes_and_hash(self):
        raw = json.dumps(generate(), ensure_ascii=False).encode('utf-8')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'flow.json'
            path.write_bytes(raw)
            before, bh = read_document(path)
            summarize(before)
            after, ah = read_document(path)
            compare(before, after)
            self.assertEqual(bh, ah)
            self.assertEqual(raw, path.read_bytes())

    def test_malformed_lists_give_clear_error(self):
        doc = generate()
        doc['flow']['welcome']['$contentActions'] = {'unexpected': 'object'}
        with self.assertRaisesRegex(ValueError, 'lista de objetos'):
            summarize(doc)


if __name__ == '__main__':
    unittest.main()
