import csv,collections,statistics as st,math,itertools,sys
rows=list(csv.DictReader(open("results/paper/per_game.csv")))
t=[r for r in rows if r.get("table") in ("common105","main105","table1") ] or rows
tables=collections.Counter(r.get("table") for r in rows); print(tables.most_common(8))
key=[k for k in rows[0] if k.lower() in("player","model","name")][0]
want=[r for r in rows if r.get("table")=="common105"]
by=collections.defaultdict(lambda:collections.defaultdict(dict))
for r in want:
    by[r[key]][int(r["variation"])][int(r["map"])]=float(r["kills"])
def rank(x):
    s=sorted(range(len(x)),key=lambda i:x[i]);o=[0.0]*len(x);i=0
    while i<len(s):
        j=i
        while j+1<len(s) and x[s[j+1]]==x[s[i]]: j+=1
        for k in range(i,j+1): o[s[k]]=(i+j)/2
        i=j+1
    return o
def sp(a,b):
    ra,rb=rank(a),rank(b);ma,mb=st.mean(ra),st.mean(rb)
    d=math.sqrt(sum((x-ma)**2 for x in ra)*sum((y-mb)**2 for y in rb))
    return sum((x-ma)*(y-mb) for x,y in zip(ra,rb))/d if d else float("nan")
names=sorted(by,key=lambda n:-st.mean(v for s in by[n].values() for v in s.values()))
print("player | all | var6 var7 var8 | swing | wins not here | same map, var a vs b rank corr")
for n in names:
    m={s:st.mean(by[n][s].values()) for s in sorted(by[n])}
    pairs=[sp([by[n][a][k] for k in range(1,36)],[by[n][b][k] for k in range(1,36)]) for a,b in itertools.combinations(sorted(by[n]),2)]
    print(f"{n[:38]:38s} {st.mean(m.values()):5.2f} | "+" ".join(f"{m[s]:5.2f}" for s in sorted(m))+f" | {max(m.values())-min(m.values()):4.2f} | {st.mean(pairs):+.2f}")
models=[n for n in names if any(k in n for k in("Opus","sol","luna","Haiku","Sonnet","GLM","Jev"))]
print("models:",models)
for a,b in itertools.combinations((6,7,8),2):
    print("across the 7 models, variation",a,"vs",b,"rank corr of mean kills",round(sp([st.mean(by[n][a].values()) for n in models],[st.mean(by[n][b].values()) for n in models]),2))
print("top two lowest variation mean:",min(st.mean(by[n][s].values()) for n in models[:2] for s in (6,7,8)),"middle highest:",max(st.mean(by[n][s].values()) for n in models[2:5] for s in (6,7,8)))
