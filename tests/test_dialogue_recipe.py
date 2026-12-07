import hashlib,unittest
from partage.common import REPO,read
from partage.catalogue import bundled
from partage.dialogue import recipe_for,pause_for

class LuisAliciaRecipe(unittest.TestCase):
    def setUp(self):self.voices={v['id']:v for v in bundled()};self.rows=[{'voice_id':'6da72fc6'},{'voice_id':'c867fcac'}]
    def test_selects_approved_pair_by_id_in_either_order(self):
        recipe=recipe_for(self.rows,self.voices);self.assertEqual(recipe['id'],'luis-alicia-es-419')
        self.assertEqual(recipe_for(list(reversed(self.rows)),self.voices)['id'],recipe['id'])
        self.voices['6da72fc6']['name']='Nom modifié';self.assertIsNotNone(recipe_for(self.rows,self.voices))
    def test_does_not_change_other_dialogues_or_solo_profiles(self):
        self.assertIsNone(recipe_for(self.rows[:1],self.voices))
        self.assertIsNone(recipe_for([{'voice_id':'8fa0d721'},{'voice_id':'f121b871'}],self.voices))
        self.assertIsNone(recipe_for(self.rows+[{'voice_id':'8fa0d721'}],self.voices))
        self.voices['6da72fc6']['language']='en';self.assertIsNone(recipe_for(self.rows,self.voices))
    def test_pauses_reproduce_accepted_timeline(self):
        recipe=recipe_for(self.rows,self.voices);timeline=read(REPO/'dialogues/Luis_Alicia_v1/reference/Luis_Alicia_dialogue_v2_reperes.json')['timeline']
        for i,row in enumerate(timeline):self.assertEqual(pause_for(recipe,row['style'],timeline[i+1]['style'] if i+1<len(timeline) else None),row['pause_after_s'])
        self.assertEqual(pause_for(recipe,'neutre','amusement'),.22)
    def test_reference_preserved_and_gain_recalculated(self):
        recipe=recipe_for(self.rows,self.voices);folder=REPO/'dialogues/Luis_Alicia_v1'
        self.assertEqual(hashlib.sha256((folder/recipe['accepted_reference']).read_bytes()).hexdigest(),recipe['accepted_reference_sha256'])
        self.assertTrue(recipe['volume_alignment']['recalculate_for_each_new_text'])
        self.assertFalse(recipe['volume_alignment']['modify_voice_profiles'])
        self.assertFalse(recipe['volume_alignment']['amplification_allowed'])

if __name__=='__main__':unittest.main()
