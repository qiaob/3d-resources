// 按动作说明（props.json）把道具挂到角色手上或摆在场景里，并跟着动作时间更新
import * as T from 'three';
const AX={x:new T.Vector3(1,0,0),y:new T.Vector3(0,1,0)},D=Math.PI/180;
const at=(ts,vs,t)=>{let i=ts.findIndex(x=>x>=t);if(i<0)return vs[vs.length-1];if(!i)return vs[0];const u=(t-ts[i-1])/(ts[i]-ts[i-1]);return Array.isArray(vs[0])?vs[i-1].map((a,j)=>a+(vs[i][j]-a)*u):vs[i-1]+(vs[i]-vs[i-1])*u};
export class PropStage{
 constructor(loader,base=''){this.L=loader;this.base=base;this.cache={};this.items=[]}
 clear(){for(const i of this.items)i.g.removeFromParent();this.items=[]}
 /** root 角色，k 角色胯高 ÷ 0.976，scene 场景，clip 是 props.json 里的一条 */
 async set(clip,root,k,scene){const my=this.job={};const L=await Promise.all((clip.props||[]).map(p=>this.cache[p.file]??=this.L.loadAsync(this.base+p.file)));if(my!==this.job)return;this.clear();
  clip.props?.forEach((p,i)=>{const m=L[i].scene.clone(true),g=new T.Group();g.add(m);m.scale.setScalar(p.scale||1);g.scale.setScalar(k);g.traverse(x=>{x.frustumCulled=false});const it={p,g,k};
   if(p.bone&&!p.path){g.position.fromArray(p.position).multiplyScalar(k);g.quaternion.fromArray(p.rotation);root.getObjectByName(p.bone).add(g)}
   else{if(!p.path){g.position.fromArray(p.position).multiplyScalar(k);g.rotation.y=(p.yaw||0)*D}scene.add(g)}
   if(p.node){m.traverse(x=>{if(!it.n&&x.name.endsWith('_'+p.node))it.n=x});if(it.n)it.q=it.n.quaternion.clone()}this.items.push(it)});this.update(0)}
 update(t){for(const{p,g,k,n,q}of this.items){g.visible=!p.show||(t>=p.show[0]&&t<p.show[1]);if(p.track){const a=at(p.track.t,p.track.v,t)*D;if(n)n.quaternion.copy(q).multiply(new T.Quaternion().setFromAxisAngle(AX[p.track.axis],a));else g.rotation.y=a}
  if(p.path){const v=at(p.path.t,p.path.v,t);g.position.set(v[0]*k,v[1]*k,v[2]*k);g.quaternion.set(v[3],v[4],v[5],v[6]).normalize()}}}
}
