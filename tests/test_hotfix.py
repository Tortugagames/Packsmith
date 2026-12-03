import io,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch,Mock
from packsmith import chatgpt as cg, services
from packsmith.chats import Chats

def stream(*events):
    return io.BytesIO(b''.join(b'data: '+json.dumps(e).encode()+b'\n\n' for e in events))

def completed(output=None):
    return {'type':'response.completed','response':{'status':'completed','output':output or []}}

class HotfixTests(unittest.TestCase):
    def test_completed_item_not_in_final_snapshot(self):
        item={'type':'message','id':'msg_test','status':'completed','role':'assistant','content':[{'type':'output_text','text':'Hallo!','annotations':[]}]}
        result=cg.parse_stream(stream({'type':'response.output_item.done','output_index':0,'item':item},completed()))
        self.assertEqual(result['output'],[item])
    def test_stream_text_only(self):
        result=cg.parse_stream(stream({'type':'response.output_text.delta','output_index':0,'content_index':0,'delta':'Hal'},{'type':'response.output_text.delta','output_index':0,'content_index':0,'delta':'lo' },completed()))
        self.assertEqual(result['output'][0]['content'][0]['text'],'Hallo')
    def test_final_text_not_duplicated(self):
        item={'type':'message','id':'msg_test','status':'completed','role':'assistant','content':[{'type':'output_text','text':'Hallo!'}]}
        result=cg.parse_stream(stream({'type':'response.output_text.delta','output_index':0,'content_index':0,'delta':'Hallo!'}, {'type':'response.output_item.done','output_index':0,'item':item},completed([item])))
        self.assertEqual(result['output'],[item])
    def test_completed_tool_call_recovered(self):
        item={'type':'function_call','id':'fc_test','call_id':'call_1','namespace':'packsmith','name':'list_mods','arguments':'{}','status':'completed'}
        result=cg.parse_stream(stream({'type':'response.output_item.done','output_index':0,'item':item},completed()))
        self.assertEqual(result['output'],[item])
    def test_partial_tool_call_never_recovered(self):
        item={'type':'function_call','call_id':'call_1','name':'stage_remove','arguments':'{}'}
        with patch.object(cg,'save_response_diagnostic'):
            result=cg.parse_stream(stream({'type':'response.output_item.added','output_index':0,'item':item},completed()))
        self.assertEqual(result['output'],[])
        with self.assertRaises(RuntimeError):
            cg.parse_stream(stream({'type':'response.output_item.done','output_index':0,'item':item}))
    def test_empty_response_no_retry(self):
        session=Mock();session.ready=True;session.redact.side_effect=lambda value,*args:value
        session.response.return_value={'output':[]}
        a=services.Assistant(None,None,session,'model')
        with self.assertRaisesRegex(RuntimeError,'ohne sichtbare Antwort'):a.ask('Hallo')
        session.response.assert_called_once();self.assertEqual(a.history,[])
    def test_bad_history_pair_excluded(self):
        with tempfile.TemporaryDirectory() as d:
            c=Chats(Path(d),Path(d)/'data')
            c.append('user','Hallo');c.append('assistant','(Keine Textantwort.)')
            c.append('user','Neue Frage');c.append('assistant','Antwort')
            self.assertEqual([x['content'] for x in c.context()],['Neue Frage','Antwort'])
            self.assertEqual(len(c.messages()),4)
    def test_diagnostic_has_no_content(self):
        with tempfile.TemporaryDirectory() as d,patch.object(cg,'APP_DIR',Path(d)):
            cg.save_response_diagnostic({'response.completed':1},[{'type':'message','content':[{'text':'secret content'}]}])
            raw=(Path(d)/'response-diagnostic.json').read_text()
            self.assertNotIn('secret content',raw)
            self.assertEqual(json.loads(raw)['output_types'],['message'])
