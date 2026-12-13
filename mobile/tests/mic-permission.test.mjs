// Claude (Anthropic), 2026-12-13 (Build 151): Req & Spec AC-02b, a denied microphone explains how to allow access.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {registerHooks} from 'node:module';
import {resolve,load} from './helpers/domain-loader.mjs';
const rn='data:text/javascript,'+encodeURIComponent(`export const Alert={alert:(...a)=>globalThis.micAlerts.push(a)};
export const Linking={openSettings:()=>{globalThis.micSettings++;return Promise.resolve();}};`);
registerHooks({resolve:(s,c,n)=>s==='react-native'?{url:rn,shortCircuit:true}:resolve(s,c,n),load});
globalThis.micAlerts=[];globalThis.micSettings=0;
const {isMicDenied,showMicDenied,MIC_DENIED}=await import('../src/features/recording/micPermission.ts');

test('a denied microphone explains how to allow it, with Open settings and a way back',()=>{
 assert.equal(isMicDenied(new Error(MIC_DENIED)),true);
 assert.equal(isMicDenied(new Error('Recording could not start. Please try again.')),false);
 showMicDenied(t=>t);
 const [title,body,buttons]=globalThis.micAlerts.at(-1);
 assert.equal(title,'Microphone access is off');
 assert.match(body,/Permissions → Microphone → Allow/);
 assert.deepEqual(buttons.map(b=>b.text),['Back to presentation','Open settings']);
 buttons[1].onPress();
 assert.equal(globalThis.micSettings,1,'Open settings opens the app settings');
});
