import mitsuba as mi, numpy as np
mi.set_variant('llvm_ad_spectral')
T=mi.ScalarTransform4f
s=mi.load_dict({'type':'scene','integrator':{'type':'path','max_depth':14},'sensor':{'type':'perspective','fov':38,'to_world':T.look_at(origin=[0,-5,2.3],target=[0,0,.9],up=[0,0,1]),'film':{'type':'hdrfilm','width':384,'height':216}},'floor':{'type':'rectangle','to_world':T.scale(8),'bsdf':{'type':'diffuse'}},'optic':{'type':'sphere','center':[0,0,1],'radius':1,'bsdf':{'type':'dielectric','int_ior':1.52}},'light':{'type':'rectangle','to_world':T.look_at(origin=[-2,2,4],target=[0,0,1],up=[0,0,1])@T.scale([1.5,2,1]),'emitter':{'type':'area','radiance':{'type':'rgb','value':[5,5,5]}}},'ambient':{'type':'constant','radiance':.05}})
a=mi.render(s,spp=48);x=a.numpy();assert np.isfinite(x).all() and x.std()>.01;print(mi.__version__,mi.variant(),x.shape,x.std());mi.util.write_bitmap('spectral-check.png',a)
