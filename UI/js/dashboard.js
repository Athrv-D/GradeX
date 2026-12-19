const analytics = async ()=>{

const response = await fetch("http://127.0.0.1:8000/dashboard/summary")
const data =    await response.json()
console.log(data)
document.getElementById("session").innerText = data.total_session;
document.getElementById("modelpaper").innerText = data.total_model_paper;
document.getElementById("totalstudentevaluated").innerText  = data.total_student_evaluated;
document.getElementById("totalevaluation").innerText = data.total_evaluation;
const div = document.createElement("div")
for(let i of data.Top_performing_session){
   let p= document.createElement("p")
   p.innerText=`SessionID:${i.session_id} | Performance:${Math.round(i.perc*100,2)}%`;
   document.getElementById("topperformingsession").append(p);


}

// document.getElementById("topperformingsession").innerHTML = `${div}`
console.log(data.Top_performing_session)

document.getElementById("lastsessionevaluated").innerText = data.recent_session; 
}
analytics()