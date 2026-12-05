#!/usr/bin/env python3
"""Mute excessive purple colour bleed in the Gloamwood panorama."""
from pathlib import Path
import cv2
import numpy as np

def mute(src,dst):
    bgr=cv2.imread(str(src))
    hsv=cv2.cvtColor(bgr,cv2.COLOR_BGR2HSV).astype(np.float32)
    h,s,v=cv2.split(hsv)
    mask=((h>=105)&(h<=175)&(s>55)&(v>45)).astype(np.float32)
    mask=cv2.GaussianBlur(mask,(0,0),2.5)[:,:,None]
    hsv[:,:,1]=hsv[:,:,1]*(1-mask[:,:,0]*.82)
    hsv[:,:,2]=hsv[:,:,2]*(1-mask[:,:,0]*.15)
    out=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR)
    cv2.imwrite(str(dst),out,[cv2.IMWRITE_JPEG_QUALITY,92])

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    mute(root/'assets/panos/gloamwood.jpg',root/'assets/panos/gloamwood.jpg')
