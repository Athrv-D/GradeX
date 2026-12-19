// const tooltipTarget = document.querySelector(".tooltip_target")
// const tooltip = document.getElementById("tooltip")
// console.log(tooltipTarget)
// console.log(tooltip)
async function checkAuthentication() {
    const response = await fetch("/auth/me",{
        method:"GET"

    });
    const data = await response.json()
    console.log(data)
    console.log(response.status)

    if(response.status==200){
        return true
    }
    else{
        return false
    }
    
}
checkAuthentication()

// const { createElement } = require("react");

// tooltipTarget.addEventListener("mouseenter",()=>{
//     tooltip.style.opacity = "1"
// })

// tooltipTarget.addEventListener("mouseleave",()=>{
//     tooltip.style.opacity = "0"
// })
// tooltipTarget.addEventListener("mousemove",(e)=>{
//     tooltip.style.right = e.clientX + -1250 +"px";
//     tooltip.style.top = e.clientY + 10 + "px";
// });
function scrollSection(id){
 

        const sections = document.getElementById(`${id}`)
        console.log("sections",sections)
        sections.scrollIntoView({
            behavior:"smooth",
            block:"start",
            inline:"center"
        })


}

 function showSection(id) {
            const sections = document.querySelectorAll(".section");
            sections.forEach(sec =>
                sec.classList.add("hidden"));
            document.getElementById(id).classList.remove("hidden")
        }



const tooltip = document.getElementById("tooltip")
console.log(tooltip)
document.addEventListener("mouseover",(e)=>{
    const target = e.target.closest("[data-tooltip]")
    if(!target) return;

    tooltip.textContent = target.dataset.tooltip;
    tooltip.style.opacity = "1";

    target.addEventListener("mousemove",moveTooltip);
})
document.addEventListener("mouseout",(e)=>{
    const target = e.target.closest("[data-tooltip")
    if(!target) return;

    tooltip.style.opacity = "0";
    target.removeEventListener("mousemove",moveTooltip)

})
function moveTooltip(e){
    const padding =10;
    let x = e.clientX + padding;
    let y = e.clientY + padding;
    if(x+ tooltip.offsetWidth>window.innerWidth){
    x = e.clientX-tooltip.offsetWidth-padding
    }
    if(y+tooltip.offsetHeight> window.innerHeight){
        y = e.clientY - tooltip.offsetHeight - padding;
    }
    tooltip.style.left = x+"px";
    tooltip.style.top = y+"px";
}
{ 
const darkBtn = document.querySelector(".dark_show")
const lightBtn = document.querySelector(".light_hide")
const body = document.body
/** @type {HTMLElement} */
const allDiv = body.querySelectorAll("div")
darkBtn.addEventListener("click",()=>{


    body.classList.toggle("dark_mode")

    
    document.querySelectorAll("ul").forEach(ul=>{
        ul.querySelectorAll("li").forEach(li=>{
        li.style.color = "black"
    })
        
    })


 
    darkBtn.classList.add("dark_hide")
    darkBtn.classList.remove("dark_show")
    lightBtn.style.color="white"
    lightBtn.classList.remove("light_hide")
    lightBtn.classList.add("light_show")
    
    const currentTheme = document.body.classList.contains("dark_mode")?"dark" : "light";
    localStorage.setItem("theme",currentTheme);
})
lightBtn.addEventListener("click",()=>{
    console.log("print")
    body.classList.remove("dark_mode")
    allDiv.forEach(div=>{
        div.classList.remove("dark_mode")
    })
     
    lightBtn.classList.remove("light_show")
    lightBtn.classList.add( "light_hide")
    darkBtn.classList.remove("dark_hide")
    darkBtn.classList.add("dark_show")
    const currentTheme = document.body.classList.contains("dark_mode")?"dark" : "light";
    localStorage.setItem("theme",currentTheme);
})
}
window.addEventListener("DOMContentLoaded",()=>{
    
    document.getElementById("darkbtn").classList.add("material-symbols-outlined")
    document.getElementById("lightbtn").classList.add("material-symbols-outlined")
    if(localStorage.getItem("theme")==="dark"){
        document.body.classList.add("dark_mode")

        document.getElementById("darkbtn").classList.remove("dark_show")
        document.getElementById("darkbtn").classList.add("dark_hide")

        document.getElementById("lightbtn").classList.remove("light_hide")
        document.getElementById("lightbtn").classList.add("light_show")

    }
    if(localStorage.getItem("theme")==="light"){
        document.body.classList.remove("dark_mode")
        document.getElementById("darkbtn").classList.remove("dark_hide")
        document.getElementById("darkbtn").classList.add("dark_show")
        document.getElementById("lightbtn").classList.remove("light_show")

    }
})

async function handleEvaluate() {
    const response = await
    fetch("http://127.0.0.1:8000/evaluation",{
        method:"GET"
    })
    const data = await response.json();
    console.log(data)
}
// const btn = document.getElementById("evaluateBtn");
// btn.addEventListener("click",()=>{
//     console.log("button clicked!")
//     handleEv()
// })
const SubmitBtn = document.getElementById("submitBtn");
SubmitBtn.addEventListener("click", async()=>{
    SubmitBtn.disabled = true
    console.log("clicked")
  await  question_input()
    SubmitBtn.disabled=false
    
},{once:true})
// const mo_input = document.getElementById("MODEL-INPUT").files
// console.log(mo_input)


// const model_input = document.getElementById("MODEL-INPUT").addEventListener("input",(event)=>{
//     console.log(event.target.value)
//     console.log(mo_input)
// })
// console.log(model_input)
// const student_input = document.getElementById("STUDENT-INPUT").addEventListener("change",handleFiles);
// const st_in = document.getElementById('STUDENT-INPUT')
// console.log(st_in)
// const student_input = document.getElementById("STUDENT-INPUT").File
// console.log(student_input)


async function question_input() {
         

    const md_in = document.getElementById('MODEL-INPUT').files[0]
    console.log(md_in,'MD')

    
    
    let question_marks = new Map();
    
    const st_in = document.getElementById('STUDENT-INPUT').files
    if(!md_in|| st_in.length===0) return alert('Select both files!')
        console.log(st_in)
        console.log(md_in.type)
    if(md_in.type!=="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
) return alert("Upload docx file!")

for(let i = 0;i<st_in.length;i++){
    if(st_in[i].type!=="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
) return alert(`Upload docx file, Student sheet ${i+1} file format is wrong!`)
}
        console.log(st_in,"ST")
    console.log(st_in.length)
            const formData = new FormData()
        formData.append("model_paper",md_in)
        formData.append("student_paper",st_in[0])
        console.log(formData)
        try{

            const response = await fetch('http://127.0.0.1:8000/submit',{
                method:'POST',
                body:formData
            })
            const result = await response.json();
            console.log("Response from server:",result)
            
            if(result){
                console.log("len",result.length)

                const input_div = document.querySelector(".input-div")
                input_div.className = "hide-input-div"
                
                const q_div = document.getElementById("question-set-off")
                q_div.id = "question-set-on"
                const show_q_div = document.getElementById("question-set-on")
                const marks_submit = document.getElementById("Question-inputbtn-off")
                marks_submit.id = "Question-inputbtn-on"
                for(let i = 0;i<result.length;i++){

                    const input = document.createElement("input");
                    
                    const card = document.createElement("div")
                    card.className = "card"
                    card.title = `Enter Max Marks Q${i+1}`;
                    const row = document.createElement("div")
                    row.className = "card-row"

                    const text = document.createElement("div")
                    text.className="question-text"
                    text.innerText = result[i]
        
                    input.type = "number";
                    input.placeholder=`marks for Q${i+1}`;
                    input.id = `id${i+1}`;
                    input.classList.add('question-input')

                    row.appendChild(text)
                    row.appendChild(input)
                    card.appendChild(row)
                    q_div.appendChild(card)
                    // show_q_div.append(result[i])
                    // show_q_div.append(document.createElement("br"));

                }
                const question_btn = document.getElementById("Question-inputbtn-on")
                const para = document.createElement("p")
                // para.innerText = "Now Evaluate!"
function questioninputCheck(){
    if(question_marks.size!==result.length){
             question_btn.disabled=false

            alert("Enter max marks for each question, Greater than zero")
    question_btn.addEventListener("click",(event)=>{

        for(let i = 0;i<result.length;i++){
            const qbtn = document.getElementById(`id${i+1}`).value
            // question_marks[`Q${i+1}`] = qbtn'
            console.log(!isNaN(qbtn),typeof(qbtn))
            console.log(Number(qbtn))
            if(Number(qbtn) <= Number.MAX_SAFE_INTEGER && Number(qbtn) > 0) {
                question_marks.set(`Q${i+1}`,qbtn)
            }
        }
    })
    }
    if(question_marks.size===result.length){

   return true}
}
question_btn.addEventListener("click",(event)=>{
    for(let i = 0;i<result.length;i++){
               const qbtn = document.getElementById(`id${i+1}`).value
               // question_marks[`Q${i+1}`] = qbtn'
               console.log(!isNaN(qbtn),typeof(qbtn))
               console.log(Number(qbtn))
               if(Number(qbtn) <= Number.MAX_SAFE_INTEGER && Number(qbtn) > 0) {
               question_marks.set(`Q${i+1}`,qbtn)
               }
           }
    question_btn.disabled = true
    if(questioninputCheck() === true){
        
    

        
    //         for(let i = 0 ;question_marks.size!==result.length;i++){
    //             for(let i = 0;i<result.length;i++){
    //     const qbtn = document.getElementById(`id${i+1}`).value
    //     // question_marks[`Q${i+1}`] = qbtn'
    //     console.log(!isNaN(qbtn),typeof(qbtn))
    //     console.log(Number(qbtn))
    //     if(Number(qbtn) <= Number.MAX_SAFE_INTEGER && Number(qbtn) > 0) {
    //     question_marks.set(`Q${i+1}`,qbtn)
    //     }
        
    // }
//     if(question_marks.size===result.length){
// i = true
//     }


            // }
           
    
        console.log("q",question_marks)
    
    console.log(question_marks.size,"size",result.length,"length")
// do{
//         question_btn.disabled=false
//          question_btn.addEventListener("click",(event)=>{
//             question_btn.disabled = true
//  for(let i = 0;i<result.length;i++){
//         const qbtn = document.getElementById(`id${i+1}`).value
//         // question_marks[`Q${i+1}`] = qbtn'
//         console.log(!isNaN(qbtn),typeof(qbtn))
//         console.log(Number(qbtn))
//         if(Number(qbtn) <= Number.MAX_SAFE_INTEGER && Number(qbtn) > 0) {
//         question_marks.set(`Q${i+1}`,qbtn)
//         }
//         console.log("q",question_marks)
//     }
    //  for(let i = 0;i<result.length;i++){
    //     const qbtn = document.getElementById(`id${i+1}`).value
    //     question_marks[`Q${i+1}`] = qbtn
    //     console.log("q",question_marks)
        
    // }

    console.log("submit happen")
    question_btn.disabled = false
    // const h_div = document.getElementById("question-set-on")
    q_div.id = "question-set-off"
    // h_div.id = "question-set-off"
    input_div.className = "input-div"
    question_btn.id = "Question-inputbtn-off"
    // const Evtbtn = document.createElement("button")
    // Evtbtn.innerText="evala"
    // const evaluateDiv   = document.createElement("div")
    // evaluateDiv.className = "evaluate";
    
    const submitBtn = document.getElementById("submitBtn")
    // submitBtn.remove();
    document.getElementById("off-para").innerText = "Now Evaluate!"
    submitBtn.innerText = "Evaluate"
    submitBtn.id = "EvaluateBtn"
    // evaluateDiv.append(Evtbtn)
    // input_div.appendChild(evaluateDiv)

    // input_div.append(para)
    
    const evtBtn = document.getElementById("EvaluateBtn")
    
    evtBtn.addEventListener("click", async () =>{
        if(!md_in || !st_in) return alert("Select both files!")
        const data =  await handleEv(md_in,st_in,question_marks)
        console.log(data)
        localStorage.setItem("evaluationData",JSON.stringify(data))
        console.log("redireceting")
        window.location.href ="/evaluation";
        
    })
    
} else{
    questioninputCheck()
}
})



async function handleEv(md_in,st_in,question_marks) {
    if(!md_in || !st_in) return alert('Select both files!')
    const formData = new FormData()

      console.log('QM',question_marks)
      console.log(md_in)
      console.log(st_in)
    //   Convert map to Object
    const mapAsObject = Object.fromEntries(question_marks);
    formData.append("question_marks",JSON.stringify(mapAsObject))
    formData.append('model_paper',md_in);
    for(let i = 0;i<st_in.length;i++){
    formData.append("student_paper",st_in[i])
        console.log("fileee",st_in[i])
    }
        

    for(let pair of formData.entries()){
        console.log(pair,"pair")
    }
    try{
        const response = await fetch('http://127.0.0.1:8000/input',{
            method:'POST',
            body: formData

        });
        const result = await response.json();
        console.log('Response from server:',result)
        return result
        
        } catch (error) {
            console.error('ERROR UPLOADING FILES:',error)
        }
        
    }
        

            }
        }catch(error){
            console.error('ERROR UPLOADING FILES:',error)
        }

}

const toggleBtnForward = document.getElementById("forward")
const toggleBtnBackward = document.getElementById("backward")
let i = 0
toggleBtnForward.addEventListener("click",()=>{
    console.log(i++)

    
})


// const darkBtn = document.getElementById("darkbtn")
// darkBtn.addEventListener("click",()=>{
//     document.body.classList.toggle("dark_mode")
//     const current
// })