import io, json, os, tempfile, time, unittest, threading, urllib.parse, urllib.request
from pathlib import Path
from unittest.mock import patch, Mock
from packsmith import chatgpt as cg

def stream(*events):
    return io.BytesIO(b''.join(b'data: '+json.dumps(event).encode()+b'\n\n' for event in events))

class IdentityTests(unittest.TestCase):
    def test_signed_identity(self):
        # Synthetic RSA public test key and signature. No production credentials.
        n='7R8hBuPgH0rOQBxD8AhYq4sgbZvXoBsUWnb9CrvAbFJsOtIgACQNgoOjV50h-7kSiJX-crilJIdp4SsAIpEjkcLaOMbGet0Zo1IkV9baobqHeTfe0mG6PRxnFhxng-fVgLhsmC6Yr1cU_wPbN3S2Df6ZkzWxhP1V7mfU7u948t7IAFEz3zCw-Kmk2KJYJipsfRl9w-sGRtHkproWj8eAXEzpWUY7LiZbqix8PcpvO4JpLu7Tqt_0T5nkZNEO7drb7HCs6Nv6B-Dc7ZlvZmDJtBzFEPlttACELfSp7Iexqync3GdHmq7Cr3KlZQ5msV8FrOXXIsRPWO_k72Y46fcL0Q'
        token='eyJhbGciOiJSUzI1NiIsImtpZCI6InRlc3QifQ.eyJpc3MiOiJodHRwczovL2F1dGgub3BlbmFpLmNvbSIsInN1YiI6InN1YmplY3QiLCJhdWQiOlsib2FpYXBwX3Rlc3QiXSwibm9uY2UiOiJub25jZSIsImlhdCI6MTAwMCwiZXhwIjoyMDAwfQ.WBpKFqAXYgLJ_liJEdkVgjUCArka3onDak9AEHX-6JPH6lRVG3VQY4qobCreYdp65Eg7Riqz5aNjS12zA7UaP_dK-hwdcVgwg2xZLsfcyrpn41F7Jt714SMhGfpslYf0d0oVnkS2j-3eCv5mYbzQJfCTn3tpRAF2NrIJ5ARQEI5RIFY0OYqZ3fz5Kf9IIaH_gRG3S4mrkMnChc3gD6ieU2_oo4nrUw5oxjOK5sG-twrFmpX9sVL-upy8ri8Z4ULsZe5DV2E88WhOeE7IDlm2wYgJgzB0c-5qctzgb6VpRsNlLH1xI4lKK6joQy3Ke5RjNO23jlpjOFO921F7HYh0-g'
        keys={'keys':[{'kty':'RSA','kid':'test','n':n,'e':'AQAB'}]}
        self.assertEqual(cg.verify_identity(token,'oaiapp_test','nonce',keys,1500)['sub'],'subject')
        for bad,aud,nonce,now in [(token,'other','nonce',1500),(token,'oaiapp_test','wrong',1500),(token,'oaiapp_test','nonce',2006),(token[:-3]+'abc','oaiapp_test','nonce',1500)]:
            with self.assertRaises(ValueError):cg.verify_identity(bad,aud,nonce,keys,now)
    def test_loopback_rejects_bad_state(self):
        errors=[]; got=[]
        def browser(url):
            q=urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
            uri=q['redirect_uri'][0]
            self.assertTrue(uri.startswith('http://127.0.0.1:'));self.assertTrue(uri.endswith('/auth/callback'))
            def call():
                try:
                    try:urllib.request.urlopen(uri+'?state=wrong&code=bad',timeout=3)
                    except urllib.error.HTTPError as e:got.append(e.code);e.close()
                    with urllib.request.urlopen(uri+'?state=correct&code=good&client_id=oaiapp_demo',timeout=3) as r:got.append(r.status)
                except Exception as e:errors.append(str(e))
            t=threading.Thread(target=call);t.start();self.addCleanup(t.join,5)
            return True
        result,uri=cg._oauth_callback({'state':'correct'},browser=browser,timeout=5)
        self.assertEqual(result['code'],'good')
        self.assertEqual(result['client_id'],'oaiapp_demo')
        self.assertFalse(errors)

class StreamTests(unittest.TestCase):
    def test_completed_and_partial(self):
        value={'status':'completed','output':[{'type':'message','content':[{'type':'output_text','text':'Hi'}]}]}
        self.assertEqual(cg.parse_stream(stream({'type':'response.output_text.delta','delta':'Hi'},{'type':'response.completed','response':value})),value)
        with self.assertRaises(RuntimeError):cg.parse_stream(stream({'type':'response.output_text.delta','delta':'Hi'}))
        with self.assertRaises(cg.PlanError):cg.parse_stream(stream({'type':'response.failed','response':{'error':{'code':'subscription_sharing_usage_limit_exceeded'}}}))
    def test_reject_api_key_and_foreign_host(self):
        with self.assertRaises(ValueError):cg._open(cg.RESOURCE+'/responses',token='sk-testabc')
        with self.assertRaises(ValueError):cg._open('https://example.test/anything',token='oauth-test')
        with self.assertRaises(RuntimeError):cg.NoRedirect().redirect_request(None,None,302,'',{},'https://example.test')

class SessionTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.path=Path(d.name)/'session.bin';self.s=cg.Session(self.path)
    def profile(self,scope=True,confirmed=True,expiry=None):
        self.s.data['active']='oaiapp_test';self.s.data['profiles']['oaiapp_test']={'client_id':'oaiapp_test','subject':'subject','email':'test@example.invalid','access_token':'oauth-test-value','refresh_token':'renew-test-value','id_token':'id-test-value','scopes':[cg.DIRECT] if scope else [],'expires_at':time.time()+500 if expiry is None else expiry,'credits_confirmed':confirmed}
    def test_no_api_fallback_without_consent(self):
        self.profile(scope=False)
        with patch.dict(os.environ,{'OPENAI_API_KEY':'sk-fake-key'}),patch.object(cg,'_open') as op:
            with self.assertRaises(ValueError):self.s.response('model',[],'',[])
            op.assert_not_called()
        self.profile(confirmed=False)
        with patch.object(cg,'_open') as op:
            with self.assertRaises(ValueError):self.s.response('model',[],'',[])
            op.assert_not_called()
    def test_storage_and_scope(self):
        self.profile();self.s.save();restored=cg.Session(self.path)
        self.assertEqual(restored.active['refresh_token'],'renew-test-value');self.assertTrue(restored.ready)
        self.assertNotIn('renew-test-value',restored.redact('renew-test-value'))
        if os.name=='nt':self.assertNotIn(b'renew-test-value',self.path.read_bytes())
        else:self.assertEqual(self.path.stat().st_mode & 0o777,0o600)
    def test_dynamic_registration(self):
        result={'id_token':'fake-id','access_token':'oauth-test','refresh_token':'refresh-test','expires_in':3600,'scope':cg.SCOPE,'token_type':'Bearer'}
        callback={'code':'synthetic-code','client_id':'oaiapp_test'}
        with patch.object(cg,'_oauth_callback',return_value=(callback,'http://127.0.0.1:12345/auth/callback')) as cb,patch.object(cg,'_json',side_effect=[result,{'keys':[]}]) as request,patch.object(cg,'verify_identity',return_value={'sub':'subject','email':'test@example.invalid'}):
            self.assertTrue(self.s.sign_in())
            params=cb.call_args.args[0]
            self.assertEqual(params['client_id'],'dynamic_agent_client');self.assertEqual(params['agent_name_hint'],'Packsmith');self.assertEqual(params['code_challenge_method'],'S256')
            form=request.call_args_list[0].kwargs['form']
            self.assertEqual(form['client_id'],'oaiapp_test');self.assertEqual(form['resource'],cg.RESOURCE)
            self.assertEqual(params['code_challenge'],cg._b64(__import__('hashlib').sha256(form['code_verifier'].encode()).digest()))
        self.assertFalse(self.s.ready);self.s.confirm_credits_disabled();self.assertTrue(self.s.ready)
        self.assertEqual(cg.Session(self.path).data['host'],self.s.data['host'])
    def test_refresh_rotates_credentials(self):
        self.profile(expiry=0)
        with patch.object(cg,'_json',return_value={'access_token':'oauth-new','refresh_token':'renew-new','expires_in':3600}) as req:
            self.assertEqual(self.s.access(),'oauth-new')
            self.assertEqual(req.call_args.kwargs['form']['client_id'],'oaiapp_test')
        self.assertEqual(cg.Session(self.path).active['refresh_token'],'renew-new')
    def test_model_catalog_and_responses_route(self):
        self.profile()
        with patch.object(cg,'_json',return_value={'models':[{'slug':'hidden','visibility':'hidden'},{'slug':'model','display_name':'Model','visibility':'list'}]}) as req:
            self.assertEqual(self.s.models(),[('model','Model')]);self.assertEqual(req.call_args.args[0],cg.RESOURCE+'/models')
        completed={'status':'completed','output':[]}
        with patch.object(cg,'_open',return_value=stream({'type':'response.completed','response':completed})) as op:
            self.assertEqual(self.s.response('model',[{'role':'user','content':'hi'}],'instruction',[]),completed)
            self.assertEqual(op.call_args.args[0],cg.RESOURCE+'/responses')
            self.assertEqual(op.call_args.kwargs['token'],'oauth-test-value')
            body=op.call_args.kwargs['body'];self.assertFalse(body['store']);self.assertTrue(body['stream']);self.assertNotIn('previous_response_id',body)
    def test_usage_limit_blocks_until_explicit_confirmation(self):
        self.profile()
        with patch.object(cg,'_open',side_effect=cg.PlanError(429,'subscription_sharing_usage_limit_exceeded')) as op:
            with self.assertRaises(cg.PlanError):self.s.response('model',[],'',[])
            with self.assertRaises(ValueError):self.s.response('model',[],'',[])
            self.assertEqual(op.call_count,1)
        self.assertFalse(cg.Session(self.path).ready)
        self.s.confirm_credits_disabled();self.assertTrue(self.s.ready)
    def test_local_logout_when_revocation_fails(self):
        self.profile()
        with patch.object(cg,'_json',side_effect=RuntimeError):self.assertFalse(self.s.sign_out())
        restored=cg.Session(self.path);self.assertFalse(restored.enabled);self.assertEqual(restored.active['client_id'],'oaiapp_test');self.assertNotIn('refresh_token',restored.active)
