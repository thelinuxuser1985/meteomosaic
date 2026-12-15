"""Сравнение rp5 и моделей Open-Meteo по дням на своей истории (для подсказки на завтра).
Запуск из папки проекта: python3 -B tools/compare_sources.py"""
import importlib.util,time,json,os
from datetime import datetime
sp=importlib.util.spec_from_file_location("tc","src/truecast.py"); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
R=lambda f:m._read_jsonl(os.path.join(m.VERIFY_DIR,f)); C=m.load_config()["city"]
fc=[x for x in R("forecasts.jsonl") if x["city"]==C]; obs=[x for x in R("observations.jsonl") if x["city"]==C]
fact={}
for o in obs: fact.setdefault(o["t"][:10],[]).append(m.obs_precip(o.get("text",""),o.get("lang","")))
T={}; P={}
for r in sorted(fc,key=lambda x:x["ts"]):
    s=r.get("src") or "rp5"; g=datetime.fromtimestamp(r["ts"]).date()
    for d in r.get("days",[]):
        if (datetime.fromisoformat(d["d"]).date()-g).days==1: P.setdefault(d["d"],{}).setdefault(s,(m._forecast_precip(d,s),d.get("pr"),d.get("tmin"),d.get("tmax")))
    for p in r["points"]:
        ts=m._point_ts(p["d"],p["h"])
        if m._bucket((ts-r["ts"])/3600)=="24": T.setdefault(int(ts),{}).setdefault(s,p["temp"])
print("ОСАДКИ накануне (прогноз, мм, мин, макс) и факт")
for d in sorted(P):
    f=fact.get(d,[]); print(d,P[d],"факт",True if any(f) else (False if len(f)>=4 else None),len(f))
by={int(o["ts"]):o["temp"] for o in obs}
E={}; sp_=[]
for ts,v in sorted(T.items()):
    o=by.get(ts,by.get(ts-1800,by.get(ts+1800)))
    if o is None or len(v)<4: continue
    for s in v: E.setdefault(s,[]).append(v[s]-o)
    E.setdefault("среднее 4",[]).append(sum(v.values())/4-o); sp_.append((round(max(v.values())-min(v.values()),1),round(abs(v["rp5"]-o),1), min(v.values())-.5<=o<=max(v.values())+.5))
for s,e in E.items(): print(s,len(e),"MAE %.2f макс %.1f"%(sum(map(abs,e))/len(e),max(map(abs,e))))
print("разброс/ошибка rp5/факт внутри",sp_)
d=json.load(open(os.path.expanduser("~/.cache/truecast/data.json")))
print({k:v for k,v in d["current"].items() if not isinstance(v,(list,dict))}); print(json.dumps(d["hourly"][:16],ensure_ascii=False)[:2600]); print(json.dumps(d["days"][:3],ensure_ascii=False)[:1200])
for ts,v in sorted(T.items()):
    if ts>time.time(): print(datetime.fromtimestamp(ts).strftime("%d %H"),v)
