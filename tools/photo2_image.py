import sys,json,gc,os,time,torch
S=sys.argv[1];M=S+'/xl';torch.set_num_threads(4);torch.set_grad_enabled(False);P=json.load(open(S+'/p5.json'));D=torch.load(S+'/emb.pt',weights_only=False);E=D['E']
from diffusers import StableDiffusionXLPipeline,UNet2DConditionModel,DPMSolverMultistepScheduler
from diffusers import AutoencoderKL
u=UNet2DConditionModel.from_pretrained(M,subfolder='unet',variant='fp16',torch_dtype=torch.float16)
# 반정밀도로 보관하고 계산하는 층만 잠깐 float32로 바꾼다
F=lambda a:a.float() if torch.is_tensor(a) and a.is_floating_point() else a
for m in u.modules():
    if isinstance(m,(torch.nn.Linear,torch.nn.Conv2d)):
        m.register_forward_pre_hook(lambda m,a:(m.float(),tuple(map(F,a)))[1]);m.register_forward_hook(lambda m,a,o:(m.half(),o)[1])
    elif not list(m.children()):m.float()
v=AutoencoderKL.from_pretrained(M,subfolder='vae',variant='fp16',torch_dtype=torch.float32)
q=StableDiffusionXLPipeline(vae=v,text_encoder=None,text_encoder_2=None,tokenizer=None,tokenizer_2=None,unet=u,scheduler=DPMSolverMultistepScheduler.from_config(D['sched'],algorithm_type='dpmsolver++',use_karras_sigmas=False,timestep_spacing='trailing'),add_watermarker=False)
q.vae.enable_tiling();u.set_attention_slice(4)
for i,k in enumerate("king1 king2 king3 yunji2 yunji3 boda1 boda2 boda3 skin1 skin2 skin3 lavender1 lavender2 lavender3".split()):
    if os.path.exists(f'{S}/raw5/{k}.png'):continue
    t=time.time();a,b,c,d=E[k]
    im=q(prompt_embeds=a,pooled_prompt_embeds=c,num_inference_steps=4,guidance_scale=1.0,width=912,height=608,generator=torch.Generator().manual_seed(40+i)).images[0]
    im.save(f'{S}/raw5/{k}.png');print(k,round(time.time()-t),flush=True)
