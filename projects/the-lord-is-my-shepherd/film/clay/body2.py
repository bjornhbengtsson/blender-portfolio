"""Body, second build: a working builder. Thick forearms, wrists and hands, broad back and shoulders, solid legs; not a gym body."""
import sys; sys.path.insert(0,'.')
import numpy as np, man, recipe as R
M={k:v for k,v in R.MACRO.items() if 'universal' not in k}; U="macrodetails/universal-male-young-"
M.update({U+"maxmuscle-averageweight":.74,U+"maxmuscle-minweight":.16,U+"averagemuscle-averageweight":.10,"macrodetails/proportions/male-young-maxmuscle-averageweight-idealproportions":.45,
"torso/torso-vshape-incr":.05,"torso/torso-muscle-dorsi-incr":.55,"torso/torso-scale-depth-incr":.28,"armslegs/*-lowerarm-muscle-incr":1.0,"armslegs/*-lowerarm-scale-depth-incr":.35,"armslegs/*-lowerarm-scale-horiz-incr":.30,"measure/measure-waist-circ-incr":.62,"measure/measure-upperarm-circ-incr":.10,"measure/measure-thigh-circ-incr":.25,"armslegs/*-upperarm-muscle-incr":.25,"armslegs/*-upperarm-shoulder-muscle-incr":.35,"armslegs/*-lowerleg-muscle-incr":.55,"armslegs/*-upperleg-muscle-incr":.25,
"armslegs/*-hand-fingers-diameter-incr":.75,"armslegs/*-hand-scale-incr":.30,"measure/measure-wrist-circ-incr":.60,"measure/measure-ankle-circ-incr":.35,"measure/measure-neck-circ-incr":.45,"armslegs/*-foot-scale-horiz-incr":.45,"stomach/stomach-tone-incr":.4,"measure/measure-shoulder-dist-incr":.12})
if __name__=='__main__':
    import girth; V=man.world(man.shape(M),1.80); np.save('body0.npy',V); import flesh; print(girth.table(V,flesh.sculpt(V,fresh=True)))
