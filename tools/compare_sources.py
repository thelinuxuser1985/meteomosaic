"""Сравнение rp5 и моделей Open-Meteo по дням на своей истории (для подсказки на завтра).
Запуск из папки проекта: python3 -B tools/compare_sources.py"""
import json,os,sys,time
from datetime import datetime
sys.path.insert(0,"plasmoid/contents/code")
from moldova_weather import metrics as m
from moldova_weather.common import VERIFY_DIR,read_jsonl
from moldova_weather.config import load_config
R=lambda f:read_jsonl(os.path.join(VERIFY_DIR,f)); C=load_config()["city"]
fc=[x for x in R("forecasts.jsonl") if x["city"]==C]; obs=[x for x in R("observations.jsonl") if x["city"]==C]
obs=m.unique_obs(obs); fact=m.day_facts(fc,obs)
T={}; P={}
for r in sorted(fc,key=lambda x:x["ts"]):
    s=r.get("src") or "rp5"; g=datetime.fromtimestamp(r["ts"]).date()
    for d in r.get("days",[]):
        if (datetime.fromisoformat(d["d"]).date()-g).days==1: P.setdefault(d["d"],{}).setdefault(s,(m.forecast_precip(d,s),d.get("pr"),d.get("tmin"),d.get("tmax")))
    for p in r["points"]:
        ts=m.point_ts(p["d"],p["h"])
        if m._bucket((ts-r["ts"])/3600)=="24": T.setdefault(int(ts),{}).setdefault(s,p["temp"])
print("ОСАДКИ накануне (прогноз, мм, мин, макс) и факт")
for d in sorted(P):
    print(d,P[d],"факт, замеров:",*fact.get(d,(None,0)))
by={int(o["ts"]):o["temp"] for o in obs}
E={}; sp_=[]
for ts,v in sorted(T.items()):
    o=by.get(ts,by.get(ts-1800,by.get(ts+1800)))
    if o is None or len(v)<4: continue
    for s in v: E.setdefault(s,[]).append(v[s]-o)
    E.setdefault("среднее 4",[]).append(sum(v.values())/4-o); sp_.append((round(max(v.values())-min(v.values()),1),round(abs(v["rp5"]-o),1), min(v.values())-.5<=o<=max(v.values())+.5))
for s,e in E.items(): print(s,len(e),"MAE %.2f макс %.1f"%(sum(map(abs,e))/len(e),max(map(abs,e))))
print("разброс/ошибка rp5/факт внутри",sp_)
d=json.load(open(os.path.expanduser("~/.cache/moldova-weather/data.json")))
print({k:v for k,v in d["current"].items() if not isinstance(v,(list,dict))}); print(json.dumps(d["hourly"][:16],ensure_ascii=False)[:2600]); print(json.dumps(d["days"][:3],ensure_ascii=False)[:1200])
for ts,v in sorted(T.items()):
    if ts>time.time(): print(datetime.fromtimestamp(ts).strftime("%d %H"),v)
