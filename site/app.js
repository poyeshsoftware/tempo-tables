'use strict';
const $=id=>document.getElementById(id);
let isChess=false, chessData, bearData, index=new Map(), problem='';
const boards=[];
for(const name of ['A','B']){
  const box=document.createElement('div');
  box.innerHTML='<strong>Side '+name+'</strong> <span class="muted" id="sum'+name+'"></span><div class="counts">'+Array.from({length:6},(_,i)=>'<label><span>P'+(i+1)+'</span><input aria-label="Side '+name+' point '+(i+1)+'" type="number" min="0" max="15" value="0"></label>').join('')+'</div>';
  $('boards').append(box); boards.push([...box.querySelectorAll('input')]);
}
const squares=[...$('coords').querySelectorAll('input')];
function setRace(a,b){
  [a,b].forEach((v,i)=>v.forEach((n,j)=>boards[i][j].value=n));render();
}
function setChess(s){s.split(' ').forEach((v,i)=>squares[i].value=v);render()}
function mode(c){
  isChess=c;$('chess').hidden=!c;$('race').hidden=c;
  $('raceTab').setAttribute('aria-pressed',String(!c));$('chessTab').setAttribute('aria-pressed',String(c));
  $('practice').innerHTML=c?'Try the opposition exercise with a friend in <a href="https://boardgammon.com/chess/">Chess Moment</a>. Compare the kings’ positions before pushing the pawn.':'Playing on <a href="https://boardgammon.com/">Boardgammon</a>? Once both sides are home, copy the counts before the roll and compare the two move orders.';
  render();
}
function chess(){
  const coords=squares.map(el=>el.value.trim().toLowerCase());
  $('grid').replaceChildren();
  $('grid').setAttribute('aria-label','White king, white pawn, black king: '+coords.join(', '));
  for(let r=7;r>=0;r--) for(let f=0;f<8;f++){
    const name='abcdefgh'[f]+(r+1),i=coords.indexOf(name),cell=document.createElement('span');
    cell.className='cell'+((r+f)%2?'':' dark');
    cell.innerHTML='<b>'+(f===0?r+1:'')+(r===0?'abcdefgh'[f]:'')+'</b>'+(i<0?'':'<span class="'+(i===2?'':'white')+'">'+['♚','♟','♚'][i]+'</span>');
    $('grid').append(cell);
  }
  if(!coords.every(v=>/^[a-h][1-8]$/.test(v)))throw Error('Use squares from a1 to h8.');
  const [w,p,b]=coords.map(v=>'abcdefgh'.indexOf(v[0])+8*(+v[1]-1));
  if(p<8||p>=56)throw Error('Place the pawn on ranks 2 through 7.');
  const offset=((p-8)*4096+w*64+b)*2;
  const x=chessData[offset],y=chessData[offset+1];
  if(y===255)throw Error('Use different squares and keep the kings at least one square apart.');
  const words=['Draw','White wins'];words[255]='Illegal';
  return '<small>White moves first</small><div class="num">'+words[x]+'</div><hr><small>Black moves first</small><div class="num">'+words[y]+'</div><hr><p>'+
  (x===255?'Black is in check. Only Black can move here.':x===y?'Moving first does not change the result under perfect play.':x?'White needs the move to force a win.':'Black must yield ground when forced to move. White would rather pass.')+'</p>';
}
function readBoard(i){
  const n=boards[i].map(el=>el.valueAsNumber),total=n.reduce((s,x)=>s+x,0);
  const el=$(i?'sumB':'sumA');
  el.textContent='';
  if(!n.every(x=>Number.isInteger(x)&&x>=0)||total<1||total>15)throw Error('Each side needs six whole counts totaling 1–15.');
  const [offset,len]=index.get(n.reduce((s,x,j)=>s+(x<<(4*j)),0));
  const pmf=Array.from({length:len},(_,j)=>bearData.getFloat64(offset+j*8,true));
  el.textContent=n.reduce((s,x,j)=>s+x*(j+1),0)+' pips · '+pmf.reduce((s,x,j)=>s+x*(j+1),0).toFixed(2)+' turns';
  return pmf;
}
function race(){
  $('sumA').textContent=$('sumB').textContent='';
  const a=readBoard(0),b=readBoard(1),n=Math.max(a.length,b.length);
  const tie=a.reduce((s,x,i)=>s+x*(b[i]||0),0);
  const late=a.reduce((s,x,i)=>s+x*b.slice(i+1).reduce((u,v)=>u+v,0),0);
  const pct=v=>(100*v).toFixed(2);
  let bars='',m=Math.max(...a,...b);
  for(let i=0;i<n;i++){
    const x=a[i]||0,y=b[i]||0;
    bars+='<div title="Turn '+(i+1)+' · A '+pct(x)+'% · B '+pct(y)+'%"><i style="height:'+100*x/m+'%"></i><i style="height:'+100*y/m+'%"></i></div>';
  }
  return '<small>A wins · A rolls first</small><div class="num">'+pct(late+tie)+'%</div><hr><small>A wins · B rolls first</small><div class="num">'+pct(late)+'%</div><p>First roll adds <b>'+pct(tie)+' percentage points</b> for A.</p><small>Finish time · turns 1–'+n+'</small><div class="bars">'+bars+'</div><span style="color:#ffc580">■ A</span> &nbsp; <span style="color:#7dd8bf">■ B</span> · probability per turn';
}
function render(){
  if(problem){$('out').textContent=problem;return}
  if(!chessData||!bearData)return;
  try{$('out').innerHTML=isChess?chess():race()}catch(e){$('out').textContent=e.message}
}
$('raceTab').onclick=()=>mode(false);$('chessTab').onclick=()=>mode(true);
$('same').onclick=()=>setRace([3,0,0,0,0,0],[3,0,0,0,0,0]);
$('equal').onclick=()=>setRace([2,3,3,3,3,1],[8,0,0,0,0,7]);
$('swap').onclick=()=>setRace(...boards.slice().reverse().map(b=>b.map(e=>e.value)));
$('opp').onclick=()=>setChess('e5 e4 e7');$('rook').onclick=()=>setChess('a6 a5 a8');$('six').onclick=()=>setChess('e6 e5 e8');
document.addEventListener('input',render);$('equal').click();mode(false);
Promise.all(['kpk.bin','bear.bin'].map(async name=>{
  const r=await fetch(name);if(!r.ok)throw Error();return r.arrayBuffer();
})).then(([k,b])=>{
  if(k.byteLength!==393216)throw Error();
  const data=new DataView(b);let j=0;
  while(j<b.byteLength){const n=data.getUint8(j+4);index.set(data.getUint32(j,true),[j+5,n]);j+=5+n*8}
  if(index.size!==54263||j!==b.byteLength)throw Error();
  chessData=new Uint8Array(k);bearData=data;render();
}).catch(()=>{problem='Tables unavailable. Reload over HTTP or run the offline CLI.';render()});
