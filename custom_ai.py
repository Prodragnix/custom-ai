import time
import requests
from PIL import Image,ImageEnhance,ImageFilter
from io import BytesIO
from config import HF_API_KEY

MODELS=[
"ByteDance/SDXL-Lightning",
"black-forest-labs/FLUX.1-dev",
"stabilityai/stable-diffusion-xl-base-1.0",
]

HEADERS={'Authorization':f'Bearer {HF_API_KEY}','Accept':'image/png'}

def generate(prompt):
    payload,last_err={'inputs':prompt},None
    for model in MODELS:
        url=f"https://router.huggingface.co/hf-inference/models/{model}"
        for _ in range(3):
            r=requests.post(url,headers=HEADERS,json=payload,timeout=120)
            ct=(r.headers.get('content-type') or '').lower()
            if r.status_code==503 and 'application/json' in ct:
                try:
                    wait_s=int(r.json().get('estimated_time',5))
                except Exception:
                    wait_s=5
                time.sleep(wait_s+1)
                continue
            if r.status_code==200 and 'application/json' not in ct:
                try:
                    return Image.open(BytesIO(r.content)).convert('RGB')
                except Exception as e:
                    last_err=f'Request Failed {e}'
            try:
                body=r.json() if 'application/json' in ct else r.text
            except Exception:
                body=r.text
            last_err=f'Request Failed {r.status_code}:{body}'
            break
    raise Exception(last_err or 'Request Failed:Satus code=500')
def postprocess(image):
    contrast=float(input('How much contrast do you want? (1 is normal) PLEASE ENTER IN DECIMALS:  '))
    brightness=float(input('How much brightness do you want? (1 is normal) PLEASE ENTER IN DECIMALS:  '))
    radius=float(input('Radius of Gaussian blur(0 is none) PLEASE ENTER IN DECIMALS:  '))
    image=ImageEnhance.Brightness(image).enhance(brightness)
    image=ImageEnhance.Contrast(image).enhance(contrast)
    return image.filter(ImageFilter.GaussianBlur(radius))

def main():
    print('WELCOME TO THE AI IMAGE ENHANCER!!!\nType exit to quit!')
    while True:
        user=input('Enter description for image (exit to quit):\n')
        if user.lower()=='exit':
            print('GOODBYE')
            break
        try:
            done=False
            print('Generating Image!')
            image=generate(user)
            while True:
                process=postprocess(image)
                process.show()
                ask2=input('Is image good? (y for yes and n for no) :').lower
                if ask2=='y' or ask2=='yes':      
                    save=input('Do you want to save the image (y for yes and n for no):\n').lower()
                    if save=='y' or save=='yes':
                        break
        except Exception:
            print('An ERROR occured!')
main()