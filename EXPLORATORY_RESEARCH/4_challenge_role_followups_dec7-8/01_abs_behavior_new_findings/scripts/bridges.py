"""Post-result diagnostic bridges: separate scale, target and adjustment changes.
No primary hypothesis or model-selection decision is changed.
"""
from common import *
from grids import Grid,smooth
def model_risks(f,q,variable='last'):
 p=[]
 for state in [1,0]:
  z=q.copy();z[variable]=state
  if variable=='exhausted':z['other_inventory']=np.where(state==1,0,np.where(q.other_inventory.gt(0),q.other_inventory,1))
  p.append(f.predict(z).mean())
 return p
def main():
 q=load();f=Fit(q,pooled=True);g=Grid(q,'A');rows=[]
 for target,mask in [('role_full',np.ones(len(q),bool)),('common_mask_role_distribution',g.mask[g.strata,g.ii,g.mi])]:
  probs=[]
  for role in ['Batter','Defense']:
   pp=model_risks(f,q[q.role.eq(role)&mask]);probs.append(pp);rows.append(dict(direction='A',target=target,role=role,p_one=pp[0],p_two=pp[1],ratio=pp[0]/pp[1]))
  rows.append(dict(direction='A',target=target,role='ratio_of_probability_ratios',ratio=(probs[1][0]/probs[1][1])/(probs[0][0]/probs[0][1])))
 # Conditional geometry/context distributions stay within each observed role.
 target=g.rawN.sum(0)*g.mask;target/=target.sum();probs=[]
 for role in ['Batter','Defense']:
  m=q.role.eq(role).to_numpy();idx=((g.strata[m]*9+g.ii[m])*len(g.rawN[0,0,0])+g.mi[m]);N=np.bincount(idx,minlength=g.ns*9*37).reshape(g.ns,9,37).astype(float);rr=[]
  for state in [1,0]:
   z=q.loc[m].copy();z['last']=state;p=f.predict(z);Y=np.bincount(idx,weights=p,minlength=g.ns*9*37).reshape(N.shape);rr.append(np.sum(target*smooth(Y)/np.maximum(smooth(N),1e-20)))
  assert all(0<=p<=1 for p in rr)
  probs.append(rr);rows.append(dict(direction='A',target='shared_kernel_grid_model_predictions',role=role,p_one=rr[0],p_two=rr[1],ratio=rr[0]/rr[1]))
 rows.append(dict(direction='A',target='shared_kernel_grid_model_predictions',role='ratio_of_probability_ratios',ratio=(probs[1][0]/probs[1][1])/(probs[0][0]/probs[0][1])))
 d=q[q.role.eq('Defense')].reset_index(drop=True);fd=Fit(d);gb=Grid(d,'B');keep=gb.mask[gb.strata,gb.ii,gb.mi]
 for name,z in [('full_cohort',d),('kernel_common_target',d[keep])]:
  pp=model_risks(fd,z,'exhausted');rows.append(dict(direction='B',target=name,role='Defense',p_exhausted=pp[0],p_available=pp[1],difference=pp[0]-pp[1],n=len(z)))
 save('diagnostic_bridges',rows);print(pd.DataFrame(rows).to_string(index=False),flush=True)
if __name__=='__main__':main()
