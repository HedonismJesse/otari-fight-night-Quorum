# Derive approximate output block/span timing from a render_voice report.
# Crossfade boundaries are reconstructed in the same order the renderer units.
import json,sys

def make(report_path,out_path):
 r=json.load(open(report_path));tempo=r.get('tempo',1.0);xf=.02;pos=0.0;spans=[]
 for i,sp in enumerate(r['spans']):
  dur=sp['end_cut']-sp['start_cut']
  spans.append({'i':i,'block':sp['block'],'start':pos/tempo,'end':(pos+dur)/tempo,'text':sp['text'][:50]})
  pos += dur-xf
  if i<len(r.get('joins',[])):
   ins=r['joins'][i].get('inserted_air',0.0)
   if ins>=.035: pos += ins-xf
 blocks=[]
 for b in sorted(set(s['block'] for s in spans)):
  xs=[s for s in spans if s['block']==b]
  blocks.append({'block':b,'start':xs[0]['start'],'end':xs[-1]['end'],'duration':xs[-1]['end']-xs[0]['start']})
 data={'voice':r['output'],'duration':r['duration'],'tempo':tempo,'blocks':blocks,'spans':spans}
 json.dump(data,open(out_path,'w',encoding='utf-8'),indent=2)
 print(out_path,r['duration'])

if __name__=='__main__':make(sys.argv[1],sys.argv[2])
