import unittest
from sync_activity import snapshot, ACCOUNT, valid_date
from validate_profile import contrast

class SnapshotTests(unittest.TestCase):
    def repo(self,name,language='TypeScript',private=False,owner=ACCOUNT,date='2026-12-01T10:00:00Z',visibility='public'):
        return {'name':name,'owner':{'login':owner},'language':language,'private':private,'visibility':visibility,'pushed_at':date}
    def test_inventory_and_exclusion(self):
        items=[self.repo('public-a'),self.repo('public-b','JS'),self.repo('secret',private=True),self.repo(ACCOUNT),self.repo('foreign',owner='other'),self.repo('internal',visibility='internal'),self.repo('public-a')]
        data=snapshot(items,'2026-12-16')
        self.assertEqual(data['repo_count'],2)
        self.assertEqual(sum(x['count'] for x in data['primary_languages']),2)
        self.assertNotIn('secret',str(data));self.assertNotIn('foreign',str(data))
    def test_public_only_injection_rejected(self):
        data=snapshot([self.repo('<script>'),self.repo('valid','<xml>'),{'name':'missing-owner','private':False}], '2026-12-16')
        self.assertEqual(data['repo_count'],1);self.assertEqual(data['primary_languages'],[])
    def test_recent_order(self):
        now=self.repo('new',date='2026-12-15T12:30:00+00:00');old=self.repo('old',date='2025-12-01T00:00:00Z')
        self.assertEqual(snapshot([old,now],'2026-12-16')['recent_repositories'][0]['name'],'new')
    def test_invalid_dates(self):
        self.assertIsNone(valid_date('not-a-date'));self.assertIsNone(valid_date(None))
    def test_critical_contrast(self):
        self.assertGreaterEqual(contrast('#ABBBC0','#192229'),4.5)
        self.assertGreaterEqual(contrast('#C6F174','#10161A'),4.5)

if __name__=='__main__':unittest.main()
