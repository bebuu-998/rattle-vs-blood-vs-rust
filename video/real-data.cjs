// Build a 40 x 40 spatial permutation from the original seeded shuffle.
// All 1,000,000 original (row,column,RGB) records are preserved, including their position keys.
const fs=require('fs'),crypto=require('crypto');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const check=(a,msg)=>{if(!a)throw new Error(msg)};
process.chdir(__dirname);
const get=n=>fs.readFileSync('../data/'+n+'.bin');
const report=JSON.parse(fs.readFileSync('../results.json','utf8'));
const source=get('input-42'),raw=get('answer'),stage=get('rows-42');
for(let [n,b] of [['input-42',source],['rows-42',stage],['answer',raw]])check(hash(b)===report.fixture_sha256[n+'.bin'],n);
const N=40, D=25, M=1000, TOTAL=N*N;
const rank=new Uint32Array(1e6);
let uv=new Uint32Array(source.buffer,source.byteOffset,2e6);
for(let i=0;i<1e6;i++){
 let x=(uv[i*2]>>>24)|((uv[i*2+1]&3)<<8),y=(uv[i*2+1]>>>2);
 rank[1000*y+x]=i
}
function counting(input,output,start,len,shift){
 let a=new BigUint64Array(input.buffer,input.byteOffset,1e6), b=new BigUint64Array(output.buffer,output.byteOffset,1e6);
 let u=new Uint32Array(input.buffer,input.byteOffset,2e6);
 let cnt=new Uint32Array(M);
 const key=shift===34?i=>u[2*i+1]>>>2:i=>((u[2*i]>>>24)|((u[2*i+1]&3)<<8));
 for(let i=start;i<start+len;i++)cnt[key(i)]++;
 for(let j=0,k=start;j<M;j++){let s=cnt[j];cnt[j]=k;k+=s}
 for(let i=start;i<start+len;i++)b[cnt[key(i)]++]=a[i];
}
function radix(input){
 let rows=Buffer.alloc(8e6),out=Buffer.alloc(8e6);counting(input,rows,0,1e6,34);
 for(let i=0;i<M;i++)counting(rows,out,1000*i,1000,24);
 return {rows,out};
}
const ref=radix(source);
check(ref.rows.equals(stage)&&ref.out.equals(raw),'original fixture');
const chips=[];
for(let y=0;y<N;y++)for(let x=0;x<N;x++){
 let j=(y*D+11)*1000+x*D+12;
 chips.push({id:y*N+x,x,y,X:x*D,Y:y*D,seed:rank[j]/1e6,r1:rank[j+1],r2:rank[j+2]});
}
for(let i=0;i<N;i++)chips.filter(a=>a.y===i).sort((a,b)=>a.r1-b.r1).forEach((a,j)=>a.u=j);
for(let i=0;i<N;i++)chips.filter(a=>a.u===i).sort((a,b)=>a.r2-b.r2).forEach((a,j)=>a.v=j);
let macro=chips.filter(a=>a.x%4===0&&a.y%4===0).sort((a,b)=>a.seed-b.seed);
macro.forEach((a,i)=>{
 for(let j=0;j<4;j++)for(let k=0;k<4;k++){
   let c=chips[a.id+j*N+k];
   c.ox=(i%10)*4+k;c.oy=Math.floor(i/10)*4+j;c.mseed=a.seed;
 }
});
const assemble=(inp,ix,iy,ox,oy)=>{
 const out=Buffer.alloc(8e6),ids=new Set();
 for(let c of chips){
  ids.add(c[ox]+N*c[oy]);
  for(let n=0;n<D;n++){
   let from=((c[iy]*D+n)*M+c[ix]*D)*8,to=((c[oy]*D+n)*M+c[ox]*D)*8;
   inp.copy(out,to,from,from+D*8);
  }
 }
 check(ids.size===TOTAL,'non-unique locations');return out;
};
// Pack input left-to-right by block column, top-to-bottom inside it.
// Every 25x25 patch is a contiguous run of 625 tagged RGB records.
// Both output frames are in ordinary row-major order.
const fixture=Buffer.alloc(8e6);
for(const c of chips)for(let n=0;n<D;n++){
 let from=((c.Y+n)*M+c.X)*8, to=((c.u*N+c.v)*D+n)*D*8;
 ref.out.copy(fixture,to,from,from+D*8);
}
const stage1=Buffer.alloc(8e6);
for(const c of chips)for(let n=0;n<D;n++){
 let from=((c.u*N+c.v)*D+n)*D*8,to=((c.Y+n)*M+c.u*D)*8;
 fixture.copy(stage1,to,from,from+D*8);
}
const truth=radix(fixture);
check(truth.out.equals(ref.out),'result mismatch');
check(stage1.equals(truth.rows),'row grouping mismatch');
check(assemble(truth.rows,'u','y','x','y').equals(ref.out),'column sort mismatch');
if(require.main===module){
 fs.writeFileSync('../data/film-input.dat',fixture);
 fs.writeFileSync('../data/film-rows.dat',truth.rows);
 console.log('All locations and full RGB reference values verified',chips.length,'unique fragments',hash(truth.out));
}
module.exports={D,N,fixture,chips,hash,check,truth};
