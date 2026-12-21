// Reproducible export of localized, curated answers. Run only when data.js or engine.js changes.
const fs=require('fs'),vm=require('vm');vm.runInThisContext(fs.readFileSync('web/data.js','utf8'));vm.runInThisContext(fs.readFileSync('web/engine.js','utf8'));
const questions={greet:'hi',thanks:'thanks',fee:'fees',duration:'duration',compare:'compare',courses:'available courses',apply:'admission process',document:'documents',scholarship:'scholarship',hostel:'hostel fee',placement:'placement',deadline:'last date',contact:'contact',campus:'campus facilities',ack:'ok',unknown:'what is capital of mars'};
const answers={};
for(let lang of ['en','hi','hinglish']){
 answers[lang]={};
 for(let [i,q] of Object.entries(questions)){
   answers[lang][i]={};
   for(let p of [null,...PROGRAMMES]){
     let r=Kriya.answer(q,{course:p?.name||null},lang);answers[lang][i][p?.name||'']=r;
   }
 }
}
fs.writeFileSync('knowledge.json',JSON.stringify({programmes:PROGRAMMES,intents:INTENTS,answers,sources:SOURCES},null,2));
