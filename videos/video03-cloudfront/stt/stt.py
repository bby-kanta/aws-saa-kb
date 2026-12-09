import sys, json, torch
from transformers import pipeline
torch.set_num_threads(3)
asr = pipeline("automatic-speech-recognition", model="openai/whisper-small", device="cpu")
ids = sys.argv[1:]
root = "/workspace/hyperframes-aws/video03"
lines = dict(json.load(open(f"{root}/voice/all_lines.json")))
out = {}
for i in ids:
    r = asr(f"{root}/project/assets/voice/src/{i}.wav", generate_kwargs={"language": "japanese", "task": "transcribe"})
    out[i] = r["text"]; print(i, "|", lines[i], "\n   ->", r["text"], flush=True)
json.dump(out, open(f"{root}/stt/stt_result.json", "w"), ensure_ascii=False, indent=1)
