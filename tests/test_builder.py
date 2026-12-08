import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from generate_demo_flow import generate
from check_flow import check
from analyze_builder_exports import analyze

class BuilderTests(unittest.TestCase):
    def test_generated_connections_valid(self):
        d=generate();self.assertEqual(check(d)['errors'],[]);self.assertEqual(len(d['flow']),7)
    def test_missing_fallback_rejected_by_import_requirement(self):
        d = generate()
        del d['flow']['fallback']
        self.assertTrue(any('bloco obrigatório ausente ou inválido: fallback' in e for e in check(d)['errors']))
    def test_null_onboarding_rejected_by_import_requirement(self):
        d = generate()
        d['flow']['onboarding'] = None
        self.assertTrue(any('bloco obrigatório ausente ou inválido: onboarding' in e for e in check(d)['errors']))
    def test_null_default_rejected_even_without_red_flags(self):
        d = generate()
        d['flow']['fallback']['$defaultOutput'] = {'stateId': None, '$invalid': False}
        d['flow']['fallback']['$invalid'] = False
        d['flow']['fallback']['$invalidOutputs'] = False
        self.assertTrue(any('fallback: saída padrão sem stateId' in e for e in check(d)['errors']))
    def test_missing_destination_rejected(self):
        d=generate();del d['flow']['welcome']['$conditionOutputs'][0]['stateId'];self.assertTrue(check(d)['errors'])
    def test_missing_target_rejected(self):
        d=generate();d['flow']['welcome']['$defaultOutput']['stateId']='missing';self.assertTrue(check(d)['errors'])
    def test_automatic_cycle_rejected(self):
        d=generate();d['flow']['error']['$defaultOutput']['stateId']='fallback'
        d['flow']['error']['$conditionOutputs']=[];d['flow']['fallback']['$conditionOutputs']=[]
        self.assertTrue(any('Ciclo' in e for e in check(d)['errors']))
    def test_conditional_exit_cycle_rejected(self):
        d=generate()
        d['flow']['fallback']['$defaultOutput']['stateId']='onboarding'
        d['flow']['fallback']['$conditionOutputs']=[{
            'stateId':'error','typeOfStateId':'state',
            'conditions':[{'source':'input','comparison':'equals','values':['sair']}]
        }]
        d['flow']['error']['$defaultOutput']['stateId']='fallback'
        d['flow']['error']['$conditionOutputs']=[]
        for key in ['fallback','error']:
            d['flow'][key]['$contentActions']=[]
        self.assertTrue(any('Ciclo automático' in e for e in check(d)['errors']))
    def test_conditional_path_to_real_wait_is_allowed(self):
        d=generate()
        d['flow']['fallback']['$defaultOutput']['stateId']='onboarding'
        d['flow']['fallback']['$conditionOutputs']=[{
            'stateId':'error','typeOfStateId':'state',
            'conditions':[{'source':'input','comparison':'equals','values':['sair']}]
        }]
        d['flow']['fallback']['$contentActions']=[]
        d['flow']['error']['$defaultOutput']['stateId']='fallback'
        d['flow']['error']['$conditionOutputs']=[]
        d['flow']['error']['$contentActions']=[{'input':{'bypass':False}}]
        self.assertFalse(any('Ciclo automático' in e for e in check(d)['errors']))
    def test_dynamic_destination_warned(self):
        d=generate();d['flow']['structure']['$defaultOutput']['stateId']='{{nextState}}';self.assertEqual(check(d)['errors'],[]);self.assertTrue(any('dinâmico' in w for w in check(d)['warnings']))
    def test_subflow_reference_without_package_warned(self):
        d = generate()
        d['flow']['structure']['shortNameOfSubflow'] = 'menu-original'
        self.assertTrue(any('conteúdo interno de subfluxos ausente' in w for w in check(d)['warnings']))
    def test_subflow_metadata_without_flow_warned(self):
        d = generate()
        d['flow']['structure']['shortNameOfSubflow'] = 'menu-original'
        d['subflows'] = [{'shortName': 'menu-original', 'configuration': {}}]
        self.assertTrue(any('conteúdo interno de subfluxos ausente' in w for w in check(d)['warnings']))
    def test_packaged_subflow_has_no_missing_content_warning(self):
        d = generate()
        d['flow']['structure']['shortNameOfSubflow'] = 'menu-original'
        d['subflows'] = [{'shortName': 'menu-original', 'flow': generate()['flow']}]
        self.assertFalse(any('conteúdo interno de subfluxos ausente' in w for w in check(d)['warnings']))
    def import_package(self):
        d = generate()
        d['flow']['structure']['shortNameOfSubflow'] = 'menu-original'
        inner = generate()['flow']
        inner['end'] = copy.deepcopy(inner['structure'])
        inner['end']['id'] = 'end'
        d['subflows'] = [{'shortName': 'menu-original', 'flow': inner, 'configuration': {}}]
        return d
    def test_import_blocks_parent_only_even_when_basic_check_passes(self):
        d = self.import_package()
        del d['subflows']
        self.assertEqual(check(d)['errors'], [])
        self.assertTrue(any('Importação bloqueada' in e for e in check(d, for_import=True)['errors']))
    def test_import_accepts_complete_package_with_empty_configuration(self):
        self.assertEqual(check(self.import_package(), for_import=True)['errors'], [])
    def test_import_requires_real_configuration_and_flow(self):
        for field, value in [('configuration', None), ('flow', {})]:
            with self.subTest(field=field):
                d = self.import_package()
                d['subflows'][0][field] = value
                self.assertTrue(check(d, for_import=True)['errors'])
    def test_import_rejects_duplicate_or_mismatched_names(self):
        d = self.import_package()
        d['subflows'].append(copy.deepcopy(d['subflows'][0]))
        self.assertTrue(any('duplicado' in e for e in check(d, for_import=True)['errors']))
        d = self.import_package()
        d['subflows'][0]['shortName'] = 'outro-menu'
        self.assertTrue(any('referências sem implementação' in e for e in check(d, for_import=True)['errors']))
    def test_import_rejects_missing_native_end_and_unknown_nested_format(self):
        d = self.import_package()
        del d['subflows'][0]['flow']['end']
        self.assertTrue(any('controle nativo válido: end' in e for e in check(d, for_import=True)['errors']))
        d = self.import_package()
        d['subflows'][0]['flow']['structure']['shortNameOfSubflow'] = 'aninhado'
        self.assertTrue(any('aninhado' in e for e in check(d, for_import=True)['errors']))
    def test_import_mode_does_not_require_subflows_for_plain_flow(self):
        self.assertEqual(check(generate(), for_import=True)['errors'], [])
    def test_import_cli_returns_nonzero_for_incomplete_package(self):
        d = self.import_package()
        del d['subflows']
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / 'export.json'
            p.write_text(json.dumps(d), encoding='utf-8')
            script = Path(__file__).resolve().parents[1] / 'scripts/check_flow.py'
            result = subprocess.run([sys.executable, str(script), str(p), '--for-import'], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(result.returncode, 1)
        self.assertTrue(json.loads(result.stdout)['errors'])
    def test_incomplete_script_rejected(self):
        d=generate();del d['flow']['script2']['$enteringCustomActions'][0]['settings']['outputVariable'];self.assertTrue(check(d)['errors'])
    def test_inventory_excludes_card_mirror_and_values(self):
        d=generate();d['flow']['script2']['$enteringCustomActions'][0]['settings']['source']='SECRET_MUST_NOT_APPEAR'
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'export.json';p.write_text(json.dumps(d),encoding='utf-8');r=analyze([p])
        self.assertEqual(r['actions']['ExecuteScriptV2']['count'],1);self.assertNotIn('SECRET_MUST_NOT_APPEAR',json.dumps(r))

if __name__=='__main__':unittest.main()
