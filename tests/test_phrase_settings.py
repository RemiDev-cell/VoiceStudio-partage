import copy,unittest
from partage.catalogue import bundled
from partage.generation import generation_settings

class ApprovedPhrase(unittest.TestCase):
    def setUp(self):
        self.voice=next(v for v in bundled() if v['id']=='96d03129')
        self.rule=self.voice['generation_overrides'][0]
    def test_corrected_phrase_uses_approved_parameters_and_seed(self):
        v=self.voice;before=copy.deepcopy(v)
        params=generation_settings(v,self.rule['text'],v['styles']['curieux'],seed=13)
        self.assertEqual(params,dict(exaggeration=.4,cfg_weight=.55,temperature=.5,seed=20261207))
        self.assertEqual(v,before)
    def test_other_texts_and_intentions_keep_original_defaults(self):
        v=self.voice
        for text,ref in [('Un testo diverso.',v['styles']['curieux']),(self.rule['text'],v['styles']['reflexion'])]:
            self.assertEqual(generation_settings(v,text,ref,seed=31),v['generation']|{'seed':31})
    def test_other_profiles_and_languages_are_unchanged(self):
        for v in bundled():
            if v['id']!='96d03129':
                self.assertEqual(generation_settings(v,self.rule['text'],v['styles']['curieux'],seed=44),v['generation']|{'seed':44})
        v=copy.deepcopy(self.voice);v['language']='en'
        self.assertEqual(generation_settings(v,self.rule['text'],v['styles']['curieux']),v['generation'])
    def test_marco_opening_uses_its_own_approved_seed(self):
        v=next(v for v in bundled() if v['id']=='8d449edc');rule=v['generation_overrides'][0]
        self.assertEqual(generation_settings(v,rule['text'],v['styles']['curieux'],seed=13),
                         dict(exaggeration=.4,cfg_weight=.55,temperature=.5,seed=20261204))
    def test_italian_corrections_do_not_cross_profiles(self):
        marco=next(v for v in bundled() if v['id']=='8d449edc')
        for voice,text in [(self.voice,marco['generation_overrides'][0]['text']),(marco,self.rule['text'])]:
            self.assertEqual(generation_settings(voice,text,voice['styles']['curieux'],seed=41),voice['generation']|{'seed':41})
    def test_both_italian_plans_recover_all_approved_parameters(self):
        from partage.common import REPO,read
        for voice_id,folder,stem in [('96d03129','Violetta_v2','Violetta_essai_v2'),('8d449edc','Marco_v2','Marco_essai_v2')]:
            v=next(v for v in bundled() if v['id']==voice_id)
            timeline=read(REPO/'voix'/folder/'essai'/(stem+'_reperes.json'))['timeline']
            for i,row in enumerate(timeline):
                params=generation_settings(v,row['text'],v['styles'][row['style']],seed=v['generation']['seed']+i)
                self.assertEqual(params,row['generation'])
