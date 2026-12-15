importScripts("https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js");
let runtime=null;
async function initialise(){
 if(runtime)return runtime;
 postMessage({type:"status",text:"Loading Pyodide runtime…"});
 runtime=await loadPyodide({indexURL:"https://cdn.jsdelivr.net/pyodide/v0.27.7/full/"});
 await runtime.loadPackage("micropip");
 postMessage({type:"status",text:"Installing BinerEx 2.0.0 from PyPI…"});
 await runtime.runPythonAsync("import micropip\nawait micropip.install('binerex==2.0.0')");
 runtime.setStdout({batched:text=>postMessage({type:"stdout",text:text+"\n"})});
 runtime.setStderr({batched:text=>postMessage({type:"stderr",text:text+"\n"})});
 postMessage({type:"ready"});
 return runtime;
}
onmessage=async event=>{
 if(!event.data||event.data.type!=="run")return;
 try{
  const py=await initialise();
  postMessage({type:"status",text:"Running Python code…"});
  const result=await py.runPythonAsync(event.data.code||"");
  let repr="";
  if(result!==undefined&&result!==null){try{repr=String(result)}catch{}if(result&&typeof result.destroy==="function")result.destroy()}
  postMessage({type:"result",repr});
 }catch(error){postMessage({type:"error",text:String(error&&error.message||error)})}
};