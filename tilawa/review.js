// What the engine heard → what the child should go over. No page code here, so tests can run it too.
//   words: {verse: [word, …]} as shown on the page. from: the verse he starts at.
// Verses the page writes with one word fewer than the engine's reference (لَّوۡمَا، مَالِيَ، وَمَالِيَ): [verse]: the joined word
const JOINED={'15:7':1,'27:20':4,'36:22':1};
export class Review{
  constructor(no,words,from){
    Object.assign(this,{no,W:words,from,verses:Object.keys(words).map(Number)});
    this.last=this.verses.at(-1);
    this.at={};this.conf={};                 // each word heard ("verse-word"): when first, and how surely
    this.seq=[];this.pos=null;               // the order of the verses, and the word he is on
    this.wrong=new Map();this.maybe=new Map();this.unsure=new Map();   // the engine's decisions, by id
  }
  word(ref){const j=JOINED[this.no+':'+ref.ayah];return j&&ref.word>j?ref.word-1:ref.word}
  // true when something the page shows may have changed
  on(e){
    const W=this.W;
    if(e.type==='position'){
      const o=e.observed[0];if(e.state!=='locked'||!o||o.word.surah!==this.no)return false;
      const v=o.word.ayah,w=this.word(o.word);if(!W[v]||v<this.from||w>W[v].length)return false;
      const key=v+'-'+w;
      this.moved=!this.pos||this.pos.v!==v||this.pos.w!==w;
      this.pos={v,w};this.at[key]??=e.timeMs;this.conf[key]=Math.max(this.conf[key]??0,o.confidence);
      // the first word is often shared by neighbouring verses, so a verse counts from its second word
      if((w>1||W[v].length===1)&&this.seq.at(-1)!==v)this.seq.push(v);
      return true;
    }
    if(e.type!=='checker')return false;
    const v=e.location.ayah,w=this.word(e.location),key=v+'-'+w;
    if(e.state==='suspected')this.maybe.set(key,e.id);else if(this.maybe.get(key)===e.id)this.maybe.delete(key);
    if(e.state==='uncertain')this.unsure.set(e.id,{key,missing:e.errorClass==='omitted_word'});else this.unsure.delete(e.id);
    if(e.state==='confirmed')this.wrong.set(e.id,{v,w,kind:e.errorClass});else if(e.state!=='suspected')this.wrong.delete(e.id);
    return true;
  }
  get far(){return this.seq.length?Math.max(...this.seq):0}
  // A verse he jumped over. The engine can miss this when he says it later (two verses swapped), so the order of
  // the verses is checked here: a jump is forgiven only if he goes back and carries on from the missed verse.
  jumps(live){
    const out={},seq=this.seq;let top=this.from-1;
    seq.forEach((v,i)=>{
      for(let m=top+1;m<v;m++)out[m]='skip';
      top=Math.max(top,v);
      if(out[v])out[v]=seq[i+1]===v+1||i===seq.length-1&&live?null:'order';
    });
    return out;
  }
  // Words he passed that the engine could not vouch for: it said so itself, or it never placed the word, or placed it
  // with no confidence. A strange word also shakes the words right after it, so only the first of a run is marked.
  doubts(sure){
    const out=new Set(),all=this.all??=this.verses.filter(v=>v>=this.from).flatMap(v=>this.W[v].map((_,k)=>v+'-'+(k+1)));
    const idx=this.idx??=new Map(all.map((k,i)=>[k,i])),end=this.pos?idx.get(this.pos.v+'-'+this.pos.w):-1;
    const hit=(...js)=>js.some(j=>sure.has(all[j])||out.has(all[j]));
    for(const{key:k,missing}of this.unsure.values()){
      if(missing&&this.conf[k]>=.4)continue;    // "perhaps left out", yet it was clearly heard
      const i=idx.get(k);if(i>2&&!hit(i-1,i,i+1))out.add(k);
    }
    // the basmala or isti'adha said first blurs the opening words
    const weak=i=>!((this.conf[all[i]]??-1)>=.1);
    for(let i=3;i<end-1;i++)if(weak(i)){
      const a=i;while(i+1<end-1&&weak(i+1))i++;
      // a verse that starts badly follows a word that ended badly
      if(!hit(a-2,a-1,a,a+1))out.add(all[a&&all[a].endsWith('-1')?a-1:a]);
    }
    return out;
  }
  // [{v, words:Set, kinds:Set, soft:Set}] by verse; soft: words that were only unclear
  errors(live=false){
    const by={},W=this.W,add=(v,w,kind)=>{const e=by[v]??={v:+v,words:new Set(),kinds:new Set(),soft:new Set()};e.words.add(w);e.kinds.add(kind)};
    for(const{v,w,kind}of this.wrong.values()){
      if(!W[v]||w>W[v].length||v===this.from&&w===1&&kind!=='skipped_passage')continue;
      if(kind==='skipped_passage'){for(let k=w;k<=W[v].length;k++)if(!((v+'-'+k)in this.at)||k===w)add(v,k,'skip')}
      else add(v,w,kind);
    }
    const j=this.jumps(live);
    for(const v in j){
      if(!j[v])continue;
      if(j[v]==='order')delete by[v];
      // its first word was heard, so perhaps he said it and the engine lost him: unclear, unless there is a surer mark
      if(j[v]==='skip'&&(v+'-1')in this.at){
        if(!by[v])W[v].forEach((_,k)=>{if(k){add(v,k+1,'unsure');by[v].soft.add(k+1)}});
      }else W[v].forEach((_,k)=>add(v,k+1,j[v]));
    }
    const sure=new Set(Object.values(by).flatMap(e=>[...e.words].map(w=>e.v+'-'+w)));
    for(const k of this.doubts(sure)){
      const[v,w]=k.split('-').map(Number);
      if(by[v]?.kinds.has('skip')||by[v]?.kinds.has('order'))continue;
      add(v,w,'unsure');by[v].soft.add(w);
    }
    return Object.values(by).sort((a,b)=>a.v-b.v);
  }
}
