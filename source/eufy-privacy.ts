import {MegaClient} from "./src/mega/client.js";
import {parseMegaInventory} from "./src/provider/inventory-normalization.js";
import {mkdtempSync,writeFileSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {execFileSync} from "node:child_process";
import assert from "node:assert/strict";
import {setTimeout as wait} from "node:timers/promises";
function inspect(data,client) {
 const cams=parseMegaInventory(data).filter(x=>x.model==="T8417");
 if(cams.length!==1)return {antal:cams.length};
 const x=cams[0];
 const direct=(!x.parentSerial||x.parentSerial===x.serial)&&x.deviceType===105&&x.channel===0;
 const admin=Boolean(x.adminUserId&&(client.isAuthenticatedUser(x.adminUserId)||
 ([1,2].includes(x.memberType)&&x.memberUserId&&client.isAuthenticatedUser(x.memberUserId))));
 return {typ:x.deviceType,direkt:direct,admin,anslutningsdata:Boolean(x.p2pDid&&x.p2pConnection),
 integritet:!direct||typeof x.reads.enabled!=="boolean"?"okänd":x.reads.enabled?"av":"på"};
}
function test(){
 const mock={isAuthenticatedUser:id=>id==="test"};
 const cam={device_sn:"T8417TEST",device_type:105,device_model:"T8417",device_channel:0,member:{admin_user_id:"test"}};
 const read=(values,extra={})=>inspect({devices:[{...cam,params:values.map(param_value=>({param_type:6250,param_value})),...extra}]},mock);
 assert.equal(read(["1"]).integritet,"på");assert.equal(read([0]).integritet,"av");
 assert.equal(read([]).integritet,"okänd");assert.equal(read([0,1]).integritet,"okänd");
 assert.equal(read([0],{parent_sn:"BASE"}).direkt,false);assert.equal(read([1]).admin,true);
 assert.equal(inspect({devices:[]},mock).antal,0);
 console.log("7 lokala kontroller godkända.");
}
import {FirstPartyPpcsSession} from "./src/stream/first-party-ppcs.js";
import {cameraSettingProfile,readCameraSetting,runConfirmedCameraSetting} from "./src/provider/camera-settings.js";
import {isIPv4} from "node:net";
const route={model:"T8417",deviceType:105,peerModel:"T8417",peerDeviceType:105,selfPeer:true,homeBaseAttached:false,channel:0};
const priv=v=>v===false?"PÅ":v===true?"AV":"okänd";
const readLocal=async s=>readCameraSetting(await s.readCameraInfo(),"T8417",105,true,"cameraEnabled");
async function change(s,desired,marker){
 if(typeof desired!=="boolean"||cameraSettingProfile(route,"cameraEnabled")?.form!=="privacy")throw Error();
 await runConfirmedCameraSetting({
  deadline:Date.now()+45000,check:()=>{},invalidate:()=>{},
  read:()=>readLocal(s),
  write:async dispatch=>{
    if(marker.sent)throw Error();
    await s.writeReviewedCameraSetting({setting:"cameraEnabled",value:desired},route,()=>{
     dispatch();marker.sent=true;
    });
  }
 },desired);
}
async function selftest(){
 test();
 for(const [raw,target,expected] of [[1,true,1],[0,false,1],[0,true,0],[1,false,0],[null,true,0],[null,false,0]]){
   let state=raw,writes=0;
   const mock={readCameraInfo:async()=>state===null?[]:[{param_type:6250,param_value:state}],
    writeReviewedCameraSetting:async(c,r,send)=>{send();writes++;state=c.value?0:1;}};
   const task=change(mock,target,{sent:false});
   if(raw===null)await assert.rejects(task);else{await task;assert.equal(await readLocal(mock),target);}
   assert.equal(writes,expected);
 }
 let n=0;
 await assert.rejects(change({readCameraInfo:async()=>[{param_type:6250,param_value:0}],
 writeReviewedCameraSetting:async(c,r,d)=>{d();n++;throw Error()}},false,{sent:false}));
 assert.equal(n,1);
 console.log("7 simulerade styrtester godkända.");
}
async function main(){
 process.umask(0o077);
 let raw="";
 for await (const chunk of process.stdin)raw+=chunk;
 const {email,password,country,serial,ip,op,dir,code}=JSON.parse(raw);
 if(!["read","on","off"].includes(op)||!isIPv4(ip)||!/^T8417[A-Z0-9]{11}$/.test(serial))return {error:"identity"};
 let phase="login";
 const marker={sent:false};
 try{
 const client=new MegaClient({email,password,country,persistentDirectory:dir});
 const auth=await client.connect(code||undefined);
 if(auth.state!=="authenticated")return {error:auth.state==="verification-required"?"verification":"captcha"};
 phase="inventory";
 const data=await client.inventory();
 const matches=data.devices.filter(d=>d.device_sn===serial);
 if(matches.length!==1)return {error:"identity"};
 const subset={devices:matches};
 const a=inspect(subset,client);
 if(!a.direkt||!a.admin||!a.anslutningsdata)return {error:"identity"};
 const x=parseMegaInventory(subset)[0];
 phase="connect";
 const dsk=(await client.dskKeys([x.serial]))[x.serial];
 if(!dsk?.key)throw Error();
 const s=new FirstPartyPpcsSession({stationSerial:x.serial,p2pDid:x.p2pDid,appConnection:x.p2pConnection,
 localAddress:ip||undefined,dskKey:dsk.key,channel:x.channel,cameraModel:x.model,cameraDeviceType:x.deviceType,
 stationModel:x.model,stationDeviceType:x.deviceType,accountId:x.adminUserId,homeBaseAttached:false,purpose:"control",maxSeconds:90,
 resolveCipherKey:async id=>(await client.getCiphers([id],x.adminUserId,x.serial)).find(c=>Number(c.cipher_id)===id)?.ecc_private_key});
 try{
 await s.start();
 phase="read";
 if(op==="read"){
  const enabled=await readLocal(s);
  return typeof enabled==="boolean"?{privacy:!enabled}:{error:"read"};
 }
 phase="control";
 await change(s,op==="off",marker);
 return {privacy:op==="on"};
 }finally{s.close();await s.waitUntilClosed();}
 }catch{return {error:marker.sent?"uncertain":phase};}
}
if(process.argv[2]==="--test")await selftest();
else {
 const result=await main().catch(()=>({error:"runtime"}));
 process.stdout.write("\nEUFY_PRIVACY_RESULT "+JSON.stringify(result)+"\n",()=>process.exit(0));
}
