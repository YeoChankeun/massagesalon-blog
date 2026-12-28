import sys,json,gc,os,time,torch
S=sys.argv[1];M=S+'/xl'
print('downloaded',flush=True)
from diffusers import StableDiffusionXLPipeline,UNet2DConditionModel,DPMSolverSDEScheduler,DPMSolverMultistepScheduler
torch.set_num_threads(4);P=json.load(open(S+'/p5.json'))
SUF=', professional interior magazine photography, bright soft natural light, airy, clean, elegant, sharp focus, high detail'
NEG='people, person, face, hands, text, letters, logo, watermark, dark, blurry, clutter, deformed, cartoon'
p=StableDiffusionXLPipeline.from_pretrained(M,unet=None,vae=None,variant='fp16',torch_dtype=torch.float32)
E={k:p.encode_prompt(v+SUF,device='cpu',negative_prompt=NEG) for k,v in P.items()};print('encoded',flush=True)
sched=p.scheduler;E={k:[x.clone() for x in v] for k,v in E.items()};del p;gc.collect()
torch.save({'E':E,'sched':dict(sched.config)},S+'/emb.pt')
