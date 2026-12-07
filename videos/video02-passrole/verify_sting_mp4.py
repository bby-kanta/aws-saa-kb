"""mp4 内の START!!: ナレーション上でダッキングされるので、0.5秒窓ごとの相関で無音区間に START!! が聞こえるかを確認。"""
import json, subprocess, numpy as np
V="/workspace/hyperframes-aws/video02"; ST=f"/workspace/hyperframes-aws/bgm/sfx/opentracks/2355/track1.mp3"
def pcm(src, ss=None, t=None):
    c=["ffmpeg","-v","error"]+(["-ss",str(ss)] if ss is not None else [])+["-i",src]+(["-t",str(t)] if t else [])+["-ac","1","-ar","8000","-f","f32le","-"]
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,dtype=np.float32)
st=pcm(ST)
for p in json.load(open(f"{V}/sting_plan.json"))["placements"]:
    seg=pcm(f"{V}/renders/video02_full.mp4",p["start_s"],p["play_s"])
    W=4000; cs=[]
    for i in range(0,min(len(seg),len(st))-W,W):
        a,b=seg[i:i+W],st[i:i+W]
        cs.append(float(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b)+1e-9)))
    cs=np.array(cs); good=(cs>0.5)
    last=[i*0.5 for i in np.where(good)[0]][-3:]
    print(p["scene_id"], f"windows {len(cs)}  START!!一致(>0.5) {good.sum()}  最後に一致した窓(秒) {last}  最終2秒 {np.round(cs[-4:],2).tolist()}")
