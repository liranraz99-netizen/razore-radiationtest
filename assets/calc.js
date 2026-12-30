/* מחשבונים אינדיקטיביים לשדה מגנטי מקווי חשמל. רזאור.
 * מודל: מוליכים ישרים אינסופיים ומקבילים (ביו־סבר), זרמים סינוסיים בתדר 50 הרץ.
 * B[mG] = 2·I[A]/r[m] לכל מוליך, סכום פאזורים לכל רכיב, ערך שקול RMS = sqrt(|Bx|²+|By|²).
 * לא כולל: שקיעת מוליכים בין עמודים, זרמי השראה בקרקע ובמעטה הכבל, זרמי שיווי, הרמוניות, מבנים ומתכות סמוכים. */
(function(){
  'use strict';
  var D2R=Math.PI/180;
  function fieldAt(conds,x,y){
    var bxr=0,bxi=0,byr=0,byi=0;
    for(var i=0;i<conds.length;i++){
      var c=conds[i];var dx=x-c.x,dy=y-c.y,r2=dx*dx+dy*dy;
      if(r2<0.0025){r2=0.0025;}
      var ir=c.I*Math.cos(c.ph*D2R),ii=c.I*Math.sin(c.ph*D2R);
      var kx=-2*dy/r2,ky=2*dx/r2;
      bxr+=kx*ir;bxi+=kx*ii;byr+=ky*ir;byi+=ky*ii;
    }
    return Math.sqrt(bxr*bxr+bxi*bxi+byr*byr+byi*byi);
  }
  function profile(conds,h,range,step){
    var pts=[];for(var x=-range;x<=range+1e-9;x+=step){pts.push([x,fieldAt(conds,x,h)]);}return pts;
  }
  function reach(conds,h,limit,range){
    // המרחק האופקי הגדול ביותר מציר הקו שבו השדה עדיין עולה על הסף (בשני הצדדים)
    var far=null;for(var x=0;x<=range;x+=0.25){if(fieldAt(conds,x,h)>limit||fieldAt(conds,-x,h)>limit){far=x;}}
    return far;
  }
  function fmt(v,d){if(v===null||!isFinite(v)){return '-';}return v.toLocaleString('he-IL',{maximumFractionDigits:d===undefined?1:d,minimumFractionDigits:0});}
  function num(el){var v=parseFloat(String(el.value).replace(',','.'));return isFinite(v)?v:0;}
  var NS='http://www.w3.org/2000/svg';
  function svgEl(n,a){var e=document.createElementNS(NS,n);for(var k in a){e.setAttribute(k,a[k]);}return e;}
  function niceMax(v){if(v<=0){return 1;}var p=Math.pow(10,Math.floor(Math.log10(v)));var m=v/p;var n=m<=1?1:m<=2?2:m<=5?5:10;return n*p;}
  function drawChart(svg,series,range,refs){
    while(svg.firstChild){svg.removeChild(svg.firstChild);}
    var W=760,H=340,L=56,R=16,T=16,B=44;svg.setAttribute('viewBox','0 0 '+W+' '+H);
    var ymax=0;series.forEach(function(s){s.pts.forEach(function(p){if(p[1]>ymax){ymax=p[1];}});});
    ymax=niceMax(Math.max(ymax,5));
    function X(x){return L+(x+range)/(2*range)*(W-L-R);}
    function Y(y){return T+(1-Math.min(y,ymax)/ymax)*(H-T-B);}
    svg.appendChild(svgEl('rect',{x:L,y:T,width:W-L-R,height:H-T-B,fill:'#fff',stroke:'#D9D6CC'}));
    for(var g=0;g<=5;g++){var yv=ymax*g/5,yy=Y(yv);svg.appendChild(svgEl('line',{x1:L,x2:W-R,y1:yy,y2:yy,stroke:'#ECEAE3'}));
      var t=svgEl('text',{x:L-8,y:yy+4,'text-anchor':'end','font-size':'12',fill:'#4B5661'});t.textContent=fmt(yv,yv<10?1:0);svg.appendChild(t);}
    var ticks=6;for(var k=0;k<=ticks;k++){var xv=-range+2*range*k/ticks,xx=X(xv);svg.appendChild(svgEl('line',{x1:xx,x2:xx,y1:T,y2:H-B,stroke:'#F1EFE9'}));
      var tx=svgEl('text',{x:xx,y:H-B+18,'text-anchor':'middle','font-size':'12',fill:'#4B5661'});tx.textContent=fmt(xv,0);svg.appendChild(tx);}
    var xl=svgEl('text',{x:(L+W-R)/2,y:H-6,'text-anchor':'middle','font-size':'12',fill:'#16212B'});xl.textContent='מרחק אופקי מציר הקו (מטר)';svg.appendChild(xl);
    var yl=svgEl('text',{x:14,y:(T+H-B)/2,'text-anchor':'middle','font-size':'12',fill:'#16212B',transform:'rotate(-90 14 '+((T+H-B)/2)+')'});yl.textContent='שדה מגנטי (mG)';svg.appendChild(yl);
    (refs||[]).forEach(function(r){if(r.v<ymax){var yy=Y(r.v);svg.appendChild(svgEl('line',{x1:L,x2:W-R,y1:yy,y2:yy,stroke:r.c,'stroke-dasharray':'6 4','stroke-width':'1.5'}));
      var lt=svgEl('text',{x:W-R-4,y:yy-5,'text-anchor':'end','font-size':'12',fill:r.c});lt.textContent=r.t;svg.appendChild(lt);}});
    series.forEach(function(s){var d='';s.pts.forEach(function(p,i){d+=(i?'L':'M')+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1);});
      svg.appendChild(svgEl('path',{d:d,fill:'none',stroke:s.c,'stroke-width':s.w||2.5,'stroke-dasharray':s.dash||''}));});
  }
  var PH={A:0,B:-120,C:120};

  /* ===== מחשבון 1: שדה כפונקציה של מרחק ===== */
  var f1=document.getElementById('calc-field');
  if(f1){
    var tbody=f1.querySelector('#cond-body');
    function presetConds(){
      var p=f1.querySelector('#preset').value,I=num(f1.querySelector('#cur')),h=num(f1.querySelector('#hmin')),s=num(f1.querySelector('#spacing'));
      var L=[];
      if(p==='flat'){L=[{x:-s,y:h,p:'A'},{x:0,y:h,p:'B'},{x:s,y:h,p:'C'}];}
      else if(p==='tri'){L=[{x:-s/2,y:h,p:'A'},{x:s/2,y:h,p:'B'},{x:0,y:h+s*0.866,p:'C'}];}
      else if(p==='vert'){L=[{x:s*0.4,y:h,p:'C'},{x:s*0.4,y:h+s,p:'B'},{x:s*0.4,y:h+2*s,p:'A'}];}
      else if(p==='double'){L=[{x:-s*0.8,y:h,p:'C'},{x:-s*0.8,y:h+s,p:'B'},{x:-s*0.8,y:h+2*s,p:'A'},{x:s*0.8,y:h,p:'C'},{x:s*0.8,y:h+s,p:'B'},{x:s*0.8,y:h+2*s,p:'A'}];}
      else if(p==='uflat'){L=[{x:-s,y:-h,p:'A'},{x:0,y:-h,p:'B'},{x:s,y:-h,p:'C'}];}
      else if(p==='utrefoil'){L=[{x:-s/2,y:-h,p:'A'},{x:s/2,y:-h,p:'B'},{x:0,y:-h+s*0.866,p:'C'}];}
      tbody.innerHTML='';
      L.forEach(function(c,i){addRow(c.x,c.y,c.p,I,i+1);});
    }
    function addRow(x,y,p,I,n){
      var tr=document.createElement('tr');
      tr.innerHTML='<th scope="row">'+n+'</th>'+
        '<td><input type="number" step="0.1" aria-label="מוליך '+n+': מיקום אופקי x במטרים" value="'+(+x.toFixed(2))+'" data-k="x"></td>'+
        '<td><input type="number" step="0.1" aria-label="מוליך '+n+': גובה y במטרים (שלילי מתחת לקרקע)" value="'+(+y.toFixed(2))+'" data-k="y"></td>'+
        '<td><select aria-label="מוליך '+n+': פאזה" data-k="p"><option'+(p==='A'?' selected':'')+'>A</option><option'+(p==='B'?' selected':'')+'>B</option><option'+(p==='C'?' selected':'')+'>C</option></select></td>'+
        '<td><input type="number" step="1" min="0" aria-label="מוליך '+n+': זרם באמפר" value="'+I+'" data-k="I"></td>';
      tbody.appendChild(tr);
    }
    function readConds(){
      var out=[];tbody.querySelectorAll('tr').forEach(function(tr){
        var g=function(k){return tr.querySelector('[data-k="'+k+'"]');};
        out.push({x:num(g('x')),y:num(g('y')),I:Math.abs(num(g('I'))),ph:PH[g('p').value]});
      });return out;
    }
    function run(){
      var conds=readConds(),h=num(f1.querySelector('#heval')),range=Math.max(10,Math.min(200,num(f1.querySelector('#range'))));
      var pts=profile(conds,h,range,range/150);
      drawChart(f1.querySelector('#chart1'),[{pts:pts,c:'#0B6A70'}],range,[{v:4,t:'4 mG',c:'#A3480F'},{v:2,t:'2 mG',c:'#0F2A3D'}]);
      var dists=[0,5,10,15,20,30,40,50,60,80,100].filter(function(d){return d<=range;});
      var rows='';dists.forEach(function(d){var b=Math.max(fieldAt(conds,d,h),fieldAt(conds,-d,h));rows+='<tr><td class="n">'+fmt(d,0)+'</td><td class="n">'+fmt(b,b<10?2:1)+'</td></tr>';});
      f1.querySelector('#tbl1').innerHTML=rows;
      var r4=reach(conds,h,4,range),r2=reach(conds,h,2,range),mx=0;pts.forEach(function(p){if(p[1]>mx){mx=p[1];}});
      f1.querySelector('#out-max').textContent=fmt(mx,1)+' mG';
      f1.querySelector('#out-4').textContent=r4===null?'בכל הטווח השדה המחושב נמוך מ־4 mG':(r4>=range?'מעבר לטווח החישוב ('+fmt(range,0)+' מ׳)':'עד כ־'+fmt(r4,1)+' מ׳ מהציר');
      f1.querySelector('#out-2').textContent=r2===null?'בכל הטווח השדה המחושב נמוך מ־2 mG':(r2>=range?'מעבר לטווח החישוב ('+fmt(range,0)+' מ׳)':'עד כ־'+fmt(r2,1)+' מ׳ מהציר');
    }
    f1.querySelector('#apply-preset').addEventListener('click',function(){presetConds();run();});
    f1.querySelector('#preset').addEventListener('change',function(){presetConds();run();});
    f1.addEventListener('input',function(e){if(e.target.id==='cur'||e.target.id==='hmin'||e.target.id==='spacing'){return;}run();});
    f1.addEventListener('change',function(e){if(e.target.id==='cur'||e.target.id==='hmin'||e.target.id==='spacing'){presetConds();}run();});
    f1.addEventListener('submit',function(e){e.preventDefault();run();});
    presetConds();run();
  }

  /* ===== מחשבון 2: השוואת סידורי פאזות בקו דו־מעגלי ===== */
  var f2=document.getElementById('calc-phase');
  if(f2){
    var ORD=[['A','B','C'],['A','C','B'],['B','A','C'],['B','C','A'],['C','A','B'],['C','B','A']];
    var COL=['#A3480F','#0B6A70','#6B4FA0','#1D6B3A','#8A5A00','#0F2A3D'];
    function run2(){
      var h=[num(f2.querySelector('#y1')),num(f2.querySelector('#y2')),num(f2.querySelector('#y3'))];
      var a=[num(f2.querySelector('#a1')),num(f2.querySelector('#a2')),num(f2.querySelector('#a3'))];
      var I1=Math.abs(num(f2.querySelector('#i1'))),I2=Math.abs(num(f2.querySelector('#i2')));
      var opp=f2.querySelector('#dir').value==='opp'?180:0;
      var he=num(f2.querySelector('#he')),range=Math.max(10,Math.min(200,num(f2.querySelector('#rng'))));
      var left=['A','B','C'];// מלמעלה למטה במעגל 1
      var res=[],series=[];
      ORD.forEach(function(o,idx){
        var conds=[];
        for(var k=0;k<3;k++){
          conds.push({x:-a[k],y:h[k],I:I1,ph:PH[left[k]]});
          conds.push({x:a[k],y:h[k],I:I2,ph:PH[o[k]]+opp});
        }
        var pts=profile(conds,he,range,range/150);
        res.push({o:o,idx:idx,b0:fieldAt(conds,0,he),b20:Math.max(fieldAt(conds,20,he),fieldAt(conds,-20,he)),b40:Math.max(fieldAt(conds,40,he),fieldAt(conds,-40,he)),r4:reach(conds,he,4,range),r2:reach(conds,he,2,range)});
        series.push({pts:pts,c:COL[idx],w:2,dash:idx%2?'5 3':''});
      });
      drawChart(f2.querySelector('#chart2'),series,range,[{v:4,t:'4 mG',c:'#A3480F'},{v:2,t:'2 mG',c:'#0F2A3D'}]);
      var best=res.slice().sort(function(p,q){return (p.r4===null?-1:p.r4)-(q.r4===null?-1:q.r4)||p.b20-q.b20;})[0];
      var rows='';
      res.forEach(function(r){
        var name='ABC / '+r.o.join('');
        rows+='<tr'+(r===best?' class="best"':'')+'><th scope="row"><span class="sw" style="background:'+COL[r.idx]+'"></span> <span class="ltr">'+name+'</span>'+(r===best?' <span class="tag">הנמוך בחישוב</span>':'')+'</th>'+
        '<td class="n">'+fmt(r.b0)+'</td><td class="n">'+fmt(r.b20)+'</td><td class="n">'+fmt(r.b40,2)+'</td>'+
        '<td class="n">'+(r.r4===null?'פחות מ־4 בכל הטווח':(r.r4>=range?'מעבר לטווח':fmt(r.r4,1)))+'</td>'+
        '<td class="n">'+(r.r2===null?'פחות מ־2 בכל הטווח':(r.r2>=range?'מעבר לטווח':fmt(r.r2,1)))+'</td></tr>';
      });
      f2.querySelector('#tbl2').innerHTML=rows;
    }
    f2.addEventListener('input',run2);f2.addEventListener('change',run2);
    f2.addEventListener('submit',function(e){e.preventDefault();run2();});
    run2();
  }

  /* ===== מחשבון 3: משך שהייה מול רמת שדה (לפי מסמך המשרד להגנת הסביבה) ===== */
  var f3=document.getElementById('calc-time');
  if(f3){
    function run3(){
      var bw=num(f3.querySelector('#bw')),t=num(f3.querySelector('#tt'));
      var o1=f3.querySelector('#out-t'),o2=f3.querySelector('#out-bw');
      if(bw<=4){o1.textContent='ברמה של עד 4 mG הממוצע היומי אינו עולה על 4 mG גם בשהייה לאורך כל היממה';}
      else{o1.textContent='פחות מ־'+fmt(72/(bw-1),1)+' שעות ביממה';}
      if(t<=0||t>24){o2.textContent='יש להזין משך שהייה גדול מאפס ועד יממה שלמה';}
      else{o2.textContent='פחות מ־'+fmt(72/t+1,1)+' mG';}
    }
    f3.addEventListener('input',run3);f3.addEventListener('submit',function(e){e.preventDefault();run3();});run3();
  }
})();
