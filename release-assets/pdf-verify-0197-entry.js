import {verifyBytes} from './pdf-verify-0197-core.js';
self.onmessage=({data:{bytes,pem}})=>{try{self.postMessage({ok:true,result:verifyBytes(bytes,pem)})}catch{self.postMessage({ok:false,code:'INVALID_CERTIFICATES'})}};
