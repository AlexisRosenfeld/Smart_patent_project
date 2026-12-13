"""Recompute presentation evidence from archived results; no model execution."""
from pathlib import Path
import csv, re, json, statistics, hashlib, collections
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
OUT=HERE/'assets'
OUT.mkdir(exist_ok=True)
csv.field_size_limit(10_000_000)
def read(rel):
    return list(csv.DictReader((ROOT/rel).open()))
def write(name,rows):
    with (OUT/name).open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
base='datasets/OUTPUT/embedding_benchmark_results/'
overall=read(base+'embedding_accuracy_overall.csv')
models=sorted({r['model'] for r in overall})
macro=[]
for m in models:
    rows=[r for r in overall if r['model']==m]
    macro.append({'model':m,**{k:100*statistics.mean(float(r[k]) for r in rows) for k in ['hit@1','hit@5','hit@10']}})
macro.sort(key=lambda r:r['hit@1'])
write('retrieval_macro.csv',macro)
labels={'bge-small':'BGE small','bge-m3':'BGE M3','patembed-base':'PatEmbed base','harrier-0.6b':'Harrier 0.6B','qwen3-embedding-0.6b':'Qwen3 0.6B','qwen3-embedding-4b':'Qwen3 4B','nemotron-embed-1b-v2':'Nemotron 1B'}
lines=[r'\begin{tikzpicture}',r'\begin{axis}[width=10.9cm,height=4.9cm,xmin=0,xmax=105,ymin=-.6,ymax=6.6,ytick={0,1,2,3,4,5,6},yticklabels={'+','.join(labels[r['model']] for r in macro)+r'},xlabel={Hit@1 (\%)},xtick={0,20,40,60,80,100},xmajorgrids=true,grid style={gray!20},axis line style={gray!35},tick style={draw=none},tick label style={font=\small},xlabel style={font=\small},clip=false]']
for i,r in enumerate(macro):
    color='teal' if 'nemotron' in r['model'] else ('rust' if 'patembed' in r['model'] else 'navy')
    lines += [f'\\addplot[xcomb,mark=*,mark size=2.5pt,line width=1.5pt,color={color}] coordinates {{({r["hit@1"]:.5f},{i})}};', f'\\node[anchor=west,font=\\small,text={color}] at (axis cs:{r["hit@1"]+1.2},{i}) {{{r["hit@1"]:.1f}}};']
lines += [r'\end{axis}',r'\end{tikzpicture}']
(OUT/'retrieval_chart.tex').write_text('\n'.join(lines))
nem=[r for r in overall if r['model']=='nemotron-embed-1b-v2']
order=['Gemini_Neon','Qwen32B_Gemini','Qwen3_14B','Qwen4_35B']
values={r['eval_set']:r for r in nem}
lines=[r'\begin{tikzpicture}',r'\begin{axis}[width=10.7cm,height=4.8cm,ymin=0,ymax=111,xmin=-.5,xmax=3.5,xtick={0,1,2,3},xticklabels={Gemini,Qwen32B,Qwen14B,Qwen4},ylabel={Hit rate (\%)},ymajorgrids=true,grid style={gray!20},axis line style={gray!35},tick style={draw=none},tick label style={font=\small},ylabel style={font=\small},legend style={at={(.5,1.04)},anchor=south,draw=none,font=\small,legend columns=2},ybar,bar width=11pt,nodes near coords,nodes near coords style={font=\scriptsize,/pgf/number format/fixed,/pgf/number format/precision=1},enlarge x limits=false]']
for k,c in [('hit@1','navy'),('hit@5','teal')]:
    lines.append(r'\addplot[fill='+c+',draw=none] coordinates {'+' '.join(f'({i},{100*float(values[s][k]):.5f})' for i,s in enumerate(order))+'};')
lines += [r'\legend{Top 1,Top 5}',r'\end{axis}',r'\end{tikzpicture}']
(OUT/'topk_chart.tex').write_text('\n'.join(lines))
variants={'Basic':'answers_basic_system_prompt.csv','Advanced':'answers_advanced_system_prompt.csv','Threshold':'answers_with_treshold.csv'}
answers={v:read('datasets/answers/'+p) for v,p in variants.items()}
key=lambda r: tuple(r[k] for k in ['eval_set','query_type','query','patent_id'])
assert all(len({key(r) for r in rows})==400 for rows in answers.values())
assert len(set.intersection(*[{key(r) for r in rows} for rows in answers.values()]))==400
pat=re.compile(r'EP[- ]?(\d{7})')
diag=[]
for v,rows in answers.items():
    for model in ['1.7b','8b','14b']:
        for typ in ['positive','negative_related','negative_unrelated']:
            subset=[r for r in rows if (r['patent_id']!='NONE' if typ=='positive' else r['query_type']==typ)]
            n=len(subset);col='answer_qwen3-'+model
            count=sum(bool(pat.search(r[col])) for r in subset)
            target=sum(bool(set(pat.findall(r[col]))&set(pat.findall(r['patent_id']))) for r in subset)
            disclaim=sum('patent data is not useful' in r[col].lower() for r in subset)
            diag.append(dict(variant=v,model=model,query_type=typ,n=n,answers_with_ep_id=count,ep_id_rate=100*count/n,answers_with_expected_id=target,exact_disclaimer=disclaim))
write('answer_diagnostics.csv',diag)
for typ in ['negative_related','negative_unrelated']:
    lines=[r'\begin{tikzpicture}[x=1.1cm,y=.72cm]']
    for j,v in enumerate(variants):lines.append(f'\\node[font=\\tiny] at ({j},.7) {{{v}}};')
    for i,m in enumerate(['1.7b','8b','14b']):
        lines.append(f'\\node[anchor=east,font=\\small] at (-.65,{-i}) {{{m.replace("b","B")}}};')
        for j,v in enumerate(variants):
            val=next(r['ep_id_rate'] for r in diag if r['variant']==v and r['model']==m and r['query_type']==typ)
            intensity=round(val*.65+8)
            lines.append(f'\\fill[rust!{intensity}!white] ({j-.48},{-i-.4}) rectangle ({j+.48},{-i+.4});')
            lines.append(f'\\node[font=\\small,text={"white" if intensity>48 else "navy"}] at ({j},{-i}) {{{val:.1f}\\%}};')
    lines.append(r'\end{tikzpicture}')
    (OUT/(typ+'_heatmap.tex')).write_text('\n'.join(lines))
threshold=answers['Threshold']; counts={}
for typ in ['negative_related','negative_unrelated']:
    vals=[max(map(float,re.findall(r"cos_sim': np.float32\(([^)]+)\)",r['retrieved']))) for r in threshold if r['query_type']==typ]
    counts[typ]={'n':len(vals),'all_context_removed':sum(x<=.3 for x in vals)}
evalrows=read('datasets/retriever_eval/eval_queries_clean.csv')
summary={'macro_averaging':'unweighted arithmetic mean over the four evaluation sets; positive queries only','macro_results':macro,'query_counts':dict(collections.Counter(r['query_type'] for r in evalrows)),'set_counts':dict(collections.Counter(r['eval_set'] for r in evalrows)),'threshold_context_removal':counts,'diagnostic_definition':'An answer contains at least one EP patent identifier matching EP[- ]?(seven digits). This is not faithfulness, correctness or a validated abstention score.','aligned_answer_queries':400,'answer_generations':3600,'gargas':'No implementation or score export found in supplied repository. No Gargas score inferred.'}
(OUT/'evidence_summary.json').write_text(json.dumps(summary,indent=2))
paths=[ROOT/'src/rag_pipeline.ipynb',ROOT/'src/embedding_retrieval_benchmark_colab.ipynb',ROOT/'src/rag/tests/patent_rag_test.ipynb',ROOT/'reports/2_intermediate/intermediate_presentation.tex',ROOT/'reports/3_final/smart_patent_report.tex',ROOT/'datasets/patent.json',ROOT/'datasets/retriever_eval/eval_queries_clean.csv']+list((ROOT/base).glob('*.csv'))+list((ROOT/'datasets/answers').glob('*.csv'))
(OUT/'source_manifest.json').write_text(json.dumps({str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},indent=2))
print(json.dumps(summary,indent=2))
