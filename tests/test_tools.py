"""Offline tests for safeguards, secret minimization and network correlation."""
import copy,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from build_knowledge import parse_body,shape,template
from blip_command import validate,assert_identity,send,local_path
from import_ws import catalog,frames_from
from check_flow import check

PROFILES=json.loads((ROOT/'config/environments.example.json').read_text(encoding='utf-8'))['profiles']

class CommandTests(unittest.TestCase):
    def test_ordinary_read_allowed(self):
        self.assertTrue(validate({'method':'get','uri':'/buckets'},PROFILES['demo-read']))
    def test_get_publish_is_not_read(self):
        for uri in ['/whatsapp-flows/publish/123','/subflows/test/publish','/subflows/test/%70ublish']:
            with self.subTest(uri=uri),self.assertRaises(ValueError):validate({'method':'get','uri':uri},PROFILES['demo-read'],True)
    def test_production_write_cannot_be_enabled_by_flag(self):
        with self.assertRaises(ValueError):validate({'method':'set','uri':'/buckets/x','resource':{},'type':'application/json'},PROFILES['demo-read'],True)
    def test_lab_write_needs_flag_and_known_resource(self):
        cmd={'method':'set','uri':'/buckets/blip_portal:builder_working_flow','resource':{},'type':'application/json'}
        with self.assertRaises(ValueError):validate(cmd,PROFILES['demo-lab'])
        self.assertFalse(validate(cmd,PROFILES['demo-lab'],True))
        cmd['uri']='/buckets/blip_portal:builder_published_flow'
        with self.assertRaises(ValueError):validate(cmd,PROFILES['demo-lab'],True)
    def test_cross_bot_and_endpoint_rejected(self):
        with self.assertRaises(ValueError):validate({'method':'get','uri':'lime://other@msging.net/buckets'},PROFILES['demo-lab'])
        bad=copy.deepcopy(PROFILES['demo-lab']);bad['commands_url']='https://example.com/commands'
        with self.assertRaises(ValueError):validate({'method':'get','uri':'/buckets'},bad)
        with self.assertRaises(ValueError):assert_identity({'to':'other@msging.net'},PROFILES['demo-lab'])
    def test_http_200_failure_and_id_mismatch_rejected(self):
        session=Mock();response=Mock(status_code=200);session.post.return_value=response
        response.json.return_value={'id':'a','status':'failure','reason':{'code':50}}
        with self.assertRaises(ValueError):send(session,'https://example.com','secret',{'id':'a'})
        self.assertEqual(session.post.call_count,1)
        response.json.return_value={'id':'different','status':'success'}
        with self.assertRaises(ValueError):send(session,'https://example.com','secret',{'id':'a'})
    def test_output_cannot_escape_local(self):
        with self.assertRaises(ValueError):local_path(ROOT/'public-response.json')

class CatalogTests(unittest.TestCase):
    def test_unquoted_postman_variable(self):
        body,status=parse_body('{"method":"set","resource":{{your_json}}}')
        self.assertEqual(status,'postman-placeholder');self.assertEqual(body['resource'],'{{your_json}}')
    def test_shape_drops_secret_and_contact_values(self):
        result=shape({'key':'SUPER-SECRET-EXAMPLE','name':'PERSON-EXAMPLE','nested':[{'phone':'99999999999'}]})
        text=json.dumps(result)
        self.assertNotIn('SUPER-SECRET',text);self.assertNotIn('PERSON-EXAMPLE',text);self.assertNotIn('99999999999',text)
        self.assertIn('nested',result)
    def test_uri_masks_contact_and_query_secret(self):
        out=template('/contexts/5511999999999@wa.gw.msging.net/x?token=SECRET')
        self.assertNotIn('5511999999999',out);self.assertNotIn('SECRET',out)
    def test_pairs_scoped_by_connection_and_preserve_multiple_requests(self):
        frames=[
          {'connection':'A','direction':'out','data':{'id':'same','method':'get','uri':'/buckets'}},
          {'connection':'B','direction':'in','data':{'id':'same','method':'get','status':'success'}},
          {'connection':'A','direction':'in','data':{'id':'same','method':'get','status':'success','resource':{'secret':'DONT-KEEP'}}},
        ]
        r=catalog(frames)
        self.assertEqual(len(r['pairs']),1);self.assertEqual(r['pairs'][0]['response_sequence'],3)
        self.assertTrue(r['frames'][1]['unmatched_response']);self.assertNotIn('DONT-KEEP',json.dumps(r))
    def test_missing_response_and_non_json_not_invented(self):
        r=catalog([{'connection':'a','direction':'out','data':{'id':'a','method':'get','uri':'/buckets'}},{'data':'binary-ish'}])
        self.assertEqual(r['unmatched_requests'],[1]);self.assertEqual(r['pairs'],[])
    def test_har_without_frames_is_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'test.har';path.write_text(json.dumps({'log':{'entries':[{'request':{'url':'wss://example.com'}}]}}),encoding='utf-8')
            self.assertEqual(list(frames_from(path)),[])

    def test_encoded_user_uri_and_binary_minimization(self):
        result=catalog([{'connection':'a','direction':'out','opcode':1,'data':{'id':'x','method':'get','uri':'/users/person%2540example.test%40blip.ai/permissions'}},
                        {'connection':'a','direction':'in','opcode':2,'data':{'encoding':'base64','value':'SECRET'}}])
        self.assertNotIn('person',json.dumps(result));self.assertNotIn('example.test',json.dumps(result))
        self.assertEqual(result['frames'][1]['kind'],'non-json-or-binary')
        self.assertNotIn('SECRET',json.dumps(result))

class FlowTests(unittest.TestCase):
    def test_example_export_has_valid_references(self):
        document=json.loads((ROOT/'examples/flows/demo-builder.json').read_text(encoding='utf-8'))
        result=check(document)
        self.assertEqual(result['errors'],[]);self.assertEqual(result['blocks'],7)
    def test_broken_reference_and_missing_root_reported(self):
        document={'flow':{'a':{'id':'a','$defaultOutput':{'stateId':'missing'}}}}
        result=check(document)
        self.assertTrue(any('destino inexistente missing' in error for error in result['errors']))
        self.assertTrue(any('Esperado exatamente um bloco root' in error for error in result['errors']))

if __name__=='__main__':unittest.main()
