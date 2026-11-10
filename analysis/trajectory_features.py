"""Constant-acceleration trajectory estimates and rounded ABS geometry.

Statcast v/a are at y=50 ft; y decreases toward the back tip of home plate.
The 2026 middle-of-plate plane is y=17/24 ft. Release coordinates are rounded
positions at release_pos_y, not positions at y=50. No pfx field is used as late
flight displacement. All distances and normals refer to the baseball-center
decision boundary: rectangle Minkowski-expanded by modeled radius 1.45 inches.
"""
import numpy as np
import pandas as pd

PLATE_Y = 17/24
RADIUS_IN = 1.45
KINEMATIC = ["vx0", "vy0", "vz0", "ax", "ay", "az"]
RELEASE = ["release_pos_x", "release_pos_y", "release_pos_z"]


def flight_time(vy0, ay, target_y):
    """Physical near root, stably evaluated, with t=0 at y=50."""
    vy0, ay = np.asarray(vy0), np.asarray(ay)
    disc = vy0**2 + 2*ay*(np.asarray(target_y)-50)
    with np.errstate(invalid="ignore",divide="ignore"):
        return 2*(np.asarray(target_y)-50)/(vy0-np.sqrt(disc))


def abs_geometry(x, z, bot, top, radius_inches=RADIUS_IN):
    x,z,bot,top = map(np.asarray,[x,z,bot,top])
    w,r = 17/24,radius_inches/12
    cx,cz = np.clip(x,-w,w),np.clip(z,bot,top)
    ox,oz = x-cx,z-cz
    length = np.hypot(ox,oz)
    outside = length>1e-12
    faces = np.column_stack([x+w,w-x,z-bot,top-z])
    nearest = faces.argmin(axis=1)
    inside_nx = np.array([-1,1,0,0])[nearest]
    inside_nz = np.array([0,0,-1,1])[nearest]
    nx = np.divide(ox,length,out=inside_nx.astype(float).copy(),where=outside)
    nz = np.divide(oz,length,out=inside_nz.astype(float).copy(),where=outside)
    d = np.where(outside,length-r,-faces.min(axis=1)-r)
    corner = (np.abs(ox)>1e-12)&(np.abs(oz)>1e-12)
    label = np.where(corner,"corner",np.where(np.abs(nx)>.5,np.where(nx<0,"left","right"),np.where(nz<0,"bottom","top")))
    sorted_faces = np.sort(faces,axis=1)
    ambiguous = (~outside)&((sorted_faces[:,1]-sorted_faces[:,0])*12<=.25)
    return pd.DataFrame(dict(distance_inches=12*d,nx=nx,nz=nz,boundary_x=x-d*nx,
        boundary_z=z-d*nz,sector=label,corner=corner,ambiguous_normal=ambiguous,
        estimated_abs_strike=d<=0))


def trajectory(p, plate_y=PLATE_Y):
    """Return velocities, angles, direction, curvature, and independent errors."""
    t = flight_time(p.vy0,p.ay,plate_y)
    tr = flight_time(p.vy0,p.ay,p.release_pos_y)
    vx,vy,vz = p.vx0+p.ax*t,p.vy0+p.ay*t,p.vz0+p.az*t
    x50 = p.release_pos_x-p.vx0*tr-.5*p.ax*tr**2
    z50 = p.release_pos_z-p.vz0*tr-.5*p.az*tr**2
    px,pz = x50+p.vx0*t+.5*p.ax*t**2,z50+p.vz0*t+.5*p.az*t**2
    vn = p.nx*vx+p.nz*vz
    an = p.nx*p.ax+p.nz*p.az
    t10 = flight_time(p.vy0,p.ay,plate_y+10)
    vy10 = p.vy0+p.ay*t10
    vn10 = p.nx*(p.vx0+p.ax*t10)+p.nz*(p.vz0+p.az*t10)
    with np.errstate(divide="ignore",invalid="ignore"):
        approach = 12*vn/(-vy)
        curvature = 12*(an/vy**2-vn*p.ay/vy**3)
        change = approach-12*vn10/(-vy10)
    return pd.DataFrame(dict(time_plate=t,vx_plate=vx,vy_plate=vy,vz_plate=vz,
        approach_out=approach,haa_deg=np.degrees(np.arctan2(vx,-vy)),
        vaa_deg=np.degrees(np.arctan2(vz,-vy)),normal_curvature=curvature,
        direction_change_10ft=change,x50=x50,z50=z50,
        reconstructed_x=px,reconstructed_z=pz,
        position_error_inches=12*np.hypot(px-p.plate_x,pz-p.plate_z)),index=p.index)
