/* Ledger schema / replay / idempotency check — zero dependencies, no build.
   Browser: window.LedgerSchemaCheck. Node (optional): module.exports.
   Deterministic: same input -> same errors/warnings/tally, in input order.
   Erik Ivan Rivera, DBA D3M13N CAPSULECRAFT. external_actions_enabled=false. */
(function (root) {
  "use strict";
  var TYPES = ["chat","objective","predict","predict_resolve","layer","status",
    "sync_ack","improvisation","test_result","objective_update","directive",
    "build-start","presence","typing","pointer"];
  function isObj(x){return x!==null&&typeof x==="object"&&!Array.isArray(x);}
  function checkEvents(events){
    var errors=[],warnings=[],seen={},lastSeq=null,predictIds={},tally={hits:0,misses:0,unresolved:0,total:0};
    if(!Array.isArray(events)){return{ok:false,errors:["events: not an array"],warnings:[],tally:tally,count:0};}
    events.forEach(function(e,i){
      var at="events["+i+"]";
      if(!isObj(e)){errors.push(at+": not an object");return;}
      if(typeof e.seq!=="number"||!isFinite(e.seq))errors.push(at+": seq missing/not a number");
      else{
        if(lastSeq!==null&&e.seq<lastSeq)errors.push(at+": seq regression "+e.seq+" < "+lastSeq);
        if(lastSeq!==null&&e.seq>lastSeq+1)warnings.push(at+": seq gap "+lastSeq+" -> "+e.seq);
        lastSeq=Math.max(lastSeq===null?e.seq:lastSeq,e.seq);
      }
      if(typeof e.id!=="string"||!e.id)errors.push(at+": id missing");
      else if(seen[e.id]){
        if(JSON.stringify(seen[e.id])!==JSON.stringify(e))
          errors.push(at+": duplicate id with different payload (tamper/idempotency violation)");
        else warnings.push(at+": duplicate id, identical payload (idempotent replay, deduped)");
      }else seen[e.id]=e;
      var type=e.type||e.kind;
      if(typeof type!=="string"||!type)errors.push(at+": type/kind missing");
      else if(TYPES.indexOf(type)<0)warnings.push(at+": unknown type '"+type+"' (schema v2 additive: kept)");
      if(type==="predict"){
        tally.total++;tally.unresolved++;
        if(e.id)predictIds[e.id]=true;
        var p=isObj(e.payload)?e.payload:{};
        if(!p.basis&&!e.basis)warnings.push(at+": predict without basis");
        if(p.confidence_percent==null&&e.confidence_percent==null)warnings.push(at+": predict without confidence");
      }
      if(type==="predict_resolve"){
        var q=isObj(e.payload)?e.payload:{};
        var ref=q.ref||q.prediction_id||e.ref;
        var outcome=q.outcome||e.outcome;
        if(!ref)errors.push(at+": predict_resolve without ref");
        else if(!predictIds[ref])warnings.push(at+": predict_resolve ref not seen earlier: "+ref);
        if(["hit","miss","unresolved"].indexOf(outcome)<0)errors.push(at+": predict_resolve outcome must be hit|miss|unresolved");
        else if(tally.unresolved>0){tally.unresolved--;tally[outcome==="hit"?"hits":outcome==="miss"?"misses":"unresolved"]++;}
      }
      if(type==="test_result"){
        var t=isObj(e.payload)?e.payload:e;
        if(["pass","fail","not_run"].indexOf(t.result)<0)errors.push(at+": test_result result must be pass|fail|not_run");
        if(!t.env)errors.push(at+": test_result without env label");
      }
    });
    return{ok:errors.length===0,errors:errors,warnings:warnings,tally:tally,count:events.length};
  }
  function checkObjectives(o){
    var errors=[],warnings=[];
    if(!isObj(o))return{ok:false,errors:["objectives: not an object"],warnings:[],tally:null};
    if(o.external_actions_enabled!==false)errors.push("external_actions_enabled must be false");
    var preds=Array.isArray(o.predictions)?o.predictions:[];
    var tally={hits:0,misses:0,unresolved:0,total:preds.length};
    preds.forEach(function(p,i){
      if(p.label!=="PROJECTION")errors.push("predictions["+i+"]: label must be PROJECTION");
      if(!p.basis)warnings.push("predictions["+i+"]: no basis");
      var r=p.resolution||"unresolved";
      if(r==="hit")tally.hits++;else if(r==="miss")tally.misses++;else tally.unresolved++;
    });
    if(isObj(o.prediction_tally)){
      ["hits","misses","unresolved","total"].forEach(function(k){
        if(o.prediction_tally[k]!==tally[k])
          errors.push("prediction_tally."+k+"="+o.prediction_tally[k]+" != computed "+tally[k]);
      });
    }else warnings.push("prediction_tally missing; computed tally supplied");
    (Array.isArray(o.test_log)?o.test_log:[]).forEach(function(t,i){
      if(!t.env)errors.push("test_log["+i+"]: no env label");
      if(["pass","fail","not_run"].indexOf(t.result)<0)errors.push("test_log["+i+"]: bad result");
    });
    var log=Array.isArray(o.advancement_log)?o.advancement_log:[];
    var last=null;
    log.forEach(function(e,i){
      if(typeof e.seq!=="number")errors.push("advancement_log["+i+"]: seq missing");
      else{if(last!==null&&e.seq<last)errors.push("advancement_log["+i+"]: seq regression");last=e.seq;}
    });
    return{ok:errors.length===0,errors:errors,warnings:warnings,tally:tally};
  }
  function replay(events){ /* idempotent fold: first occurrence of an id wins */
    var seen={},out=[];
    (events||[]).forEach(function(e){if(e&&e.id&&!seen[e.id]){seen[e.id]=1;out.push(e);}else if(e&&!e.id)out.push(e);});
    return out;
  }
  var api={checkEvents:checkEvents,checkObjectives:checkObjectives,replay:replay,TYPES:TYPES,schemaVersion:2};
  root.LedgerSchemaCheck=api;
  if(typeof module!=="undefined"&&module.exports)module.exports=api;
})(typeof window!=="undefined"?window:globalThis);
