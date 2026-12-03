"""From repository root: python docs/final/questions.py"""
from pathlib import Path
import matplotlib
import numpy as np
from PIL import Image

errors = []

def check(a, ranks, decay=False):
    u, s, v = np.linalg.svd(a, full_matrices=False)
    if decay:
        print('k95,k99', np.searchsorted(np.cumsum(s*s)/sum(s*s), [.95,.99])+1)
    sse = []
    for k in ranks:
        residual = np.linalg.norm(a-np.einsum("ij,jl->il",u[:,:k]*s[:k],v[:k]))
        tail = np.linalg.norm(s[k:])
        errors.append(abs(tail-residual))
        np.testing.assert_allclose(residual,tail,rtol=0,atol=1e-8)
        sse.append(residual**2)
        if decay:
            print(k,residual,tail,10*np.log10(a.size/residual**2))
    return np.array(sse)

camera = np.asarray(Image.open('data/camera.png'),float)/255
check(camera,[3,5,20,50],True)
portrait = Path(matplotlib.get_data_path())/'sample_data'/'grace_hopper.jpg'
rgb = np.asarray(Image.open(portrait).convert('RGB'),float)[44:556]/255
assert rgb.shape == (512,512,3)
check(rgb.mean(axis=2),[20],True)
check(np.random.default_rng(5020).permutation(camera.ravel()).reshape(camera.shape),[20],True)
planes = np.moveaxis(rgb,2,0)
for distortion in (sum(check(a,[10,20,40]) for a in planes),
                   check(np.vstack(planes),[15,30,60])):
    print('RGB PSNR',10*np.log10(rgb.size/distortion))
print('maximum norm difference',max(errors))
