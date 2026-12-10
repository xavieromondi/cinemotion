// SPDX-License-Identifier: Apache-2.0
export const limits=[[0,90],[-90,90],[-45,45],[-20,70]];
export const movements={
 linear:"Direct, constant-rate progression",
 circular:"Coordinated pan and jib arc; not a full physical orbit",
 radial:"Approach or retreat along a rail aligned with the subject",
 flowing:"Smooth coordinated ease-in and ease-out",
 rhythmic:"Repeated forward and backward motion",
 progressive:"Gradual acceleration toward the end pose",
 zigzag:"Alternating framing and elevation",
 random:"Seeded, repeatable bounded variations"
};
const ease=t=>t**3*(10-15*t+6*t*t);
const mix=(a,b,t)=>a.map((x,i)=>x+(b[i]-x)*t);
function noise(seed,i,j){let x=(seed^Math.imul(i+1,0x9e3779b1)^Math.imul(j+1,0x85ebca6b))>>>0;x^=x>>>16;x=Math.imul(x,0x7feb352d);x^=x>>>15;return (x>>>0)/4294967295}
export function poseAt(c,t){
 if(!Object.hasOwn(movements,c.movement)||!Number.isFinite(t)||t<0||t>1||!Number.isInteger(c.seed)||c.seed<0||c.seed>2147483647||!Number.isFinite(c.duration)||c.duration<1||c.duration>120)throw Error("Invalid movement configuration");
 for(const p of [c.start,c.end])if(!Array.isArray(p)||p.length!==4||p.some((v,i)=>!Number.isFinite(v)||v<limits[i][0]||v>limits[i][1]))throw Error("Invalid pose");
 if(t===0)return [...c.start];if(t===1)return [...c.end];
 const s=ease(t), envelope=Math.sin(Math.PI*t)**2;
 let p=mix(c.start,c.end,s);
 switch(c.movement){
 case "linear":p=mix(c.start,c.end,t);break;
 case "radial":p=mix(c.start,c.end,s);break;
 case "progressive":p=mix(c.start,c.end,t*t);break;
 case "circular":p[1]+=25*envelope*Math.sin(2*Math.PI*t);p[3]+=18*envelope;break;
 case "rhythmic":p=mix(c.start,c.end,s+0.22*envelope*Math.sin(6*Math.PI*t));break;
 case "zigzag":p[1]+=30*envelope*Math.asin(Math.sin(6*Math.PI*t))*2/Math.PI;p[2]+=12*envelope*Math.asin(Math.sin(6*Math.PI*t+Math.PI/2))*2/Math.PI;break;
 case "random":{const k=Math.floor(t*6),u=ease(t*6-k);p=p.map((v,i)=>v+envelope*[12,25,12,15][i]*(2*((1-u)*noise(c.seed,k,i)+u*noise(c.seed,k+1,i))-1));break;}
 }
 return p.map((v,i)=>Math.max(limits[i][0],Math.min(limits[i][1],v)));
}
