import hashlib,json,tempfile,unittest
from pathlib import Path
import actualizar as a


def catalogue(count=12):
    return {'groups':[{'name':'Deportes','stations':[{'name':'DAZN 1 1080p **','url':'acestream://'+format(i+1,'040x')} for i in range(count)]}]}


class ExtractorTests(unittest.TestCase):
    def test_exact_ids_are_unique_despite_case_and_caption(self):
        data=catalogue();data['groups'][0]['stations'] += [{'name':'Otro nombre','url':'ACESTREAM://'+format(1,'040X')}]
        self.assertEqual(len(a.normalize(data)),12)
    def test_distinct_same_quality_signals_are_preserved(self):self.assertEqual(len(a.normalize(catalogue())),12)
    def test_reviewed_name_quality_logo_and_country_are_preserved(self):
        data={'groups':[{'stations':[{'name':name,'url':'acestream://'+format(i+1,'040x')} for i,name in enumerate(['MOVISTAR PLUS 1080p **','A Punt 720p *','Bein Sports 3 TR 720p *'])]}]}
        rows=[r[1]for r in a.normalize(data)];self.assertEqual({r['official']for r in rows},{'Movistar Plus+','À Punt','beIN SPORTS 3 [TR]'});self.assertTrue(all(r['logo']for r in rows));self.assertIn('Movistar Plus+ 1080p',{r['name']for r in rows})
    def test_foreign_transports_and_invalid_hashes_are_rejected(self):
        data=catalogue();data['groups'][0]['stations'] += [{'name':'Bad','url':url}for url in ['https://example.invalid/video','acestream://wrong','acestream://'+'a'*40+'?extra=1']];self.assertEqual(len(a.normalize(data)),12)
    def test_unknown_channel_is_not_assigned_a_country_logo_or_identity(self):
        data={'groups':[{'stations':[{'name':'Unreviewed station 720p','url':'acestream://'+'a'*40}]}]};row=a.normalize(data)[0][1];self.assertEqual(row['name'],'Unreviewed station 720p');self.assertIsNone(row['logo'])
    def test_wrong_structures_fail_instead_of_using_the_page_example(self):
        for data in ['<html>example</html>',{}, {'groups':None},{'groups':[{'stations':None}]},{'groups':[{'stations':[None]}]}]:
            with self.assertRaises(ValueError):a.normalize(data)
    def test_last_valid_list_survives_failed_empty_and_partial_readings(self):
        with tempfile.TemporaryDirectory()as d:
            p=Path(d)/'channels.m3u';a.update(p,lambda:catalogue(40));before=p.read_bytes()
            for loader in [lambda:catalogue(1),lambda:{'groups':[]},lambda:(_ for _ in ()).throw(OSError('not published'))]:self.assertEqual(a.update(p,loader)['status'],'retained');self.assertEqual(p.read_bytes(),before)
    def test_first_incomplete_capture_does_not_create_a_playlist(self):
        with tempfile.TemporaryDirectory()as d:
            p=Path(d)/'channels.m3u'
            with self.assertRaises(ValueError):a.update(p,lambda:catalogue(1))
            self.assertFalse(p.exists())
    def test_unchanged_capture_leaves_the_file_and_no_temporary_files(self):
        with tempfile.TemporaryDirectory()as d:
            p=Path(d)/'channels.m3u';a.update(p,lambda:catalogue());stamp=p.stat().st_mtime_ns;self.assertEqual(a.update(p,lambda:catalogue())['status'],'unchanged');self.assertEqual(p.stat().st_mtime_ns,stamp);self.assertEqual(len(list(Path(d).iterdir())),1)
    def test_every_reviewed_logo_is_original_and_content_addressed(self):
        for item in a.review().values():
            filename=item['Logo'];data=(a.ROOT/'logos'/filename).read_bytes();self.assertEqual(hashlib.sha256(data).hexdigest(),filename[3:].split('.')[0])
    def test_m3u_has_one_plain_acestream_link_per_entry(self):
        output=a.render(a.normalize(catalogue()));self.assertTrue(output.startswith('#EXTM3U\n'));self.assertEqual(a.previous_count(output),12);self.assertEqual(output.count('#EXTINF:'),12);self.assertNotIn('\r',output)

if __name__=='__main__':unittest.main()
