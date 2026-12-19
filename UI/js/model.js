
const modelinfo = async()=>  {
    const modelId = document.body.dataset.modelId;
    const sessionId = document.body.dataset.sessionId;
    console.log(modelId,sessionId)

    const modelPaper = await fetch(`http://127.0.0.1:8000/sessions/${sessionId}/modelpaper/${modelId}`)
    const modelPaperData = await modelPaper.json()
    const modelInfo = await fetch(`http://127.0.0.1:8000/sessions/${sessionId}/${modelId}/modelinfo`);
    const modelInfoAnalytics = await fetch(`http://127.0.0.1:8000/analytics/${sessionId}/${modelId}`)
    const analyticsData = await modelInfoAnalytics.json();
    console.log(analyticsData)
    const modelData = await modelInfo.json();
    console.log(modelData);
    console.log(modelPaperData);
    document.getElementById("modelinfo-name").innerHTML = `Model Paper - ${modelPaperData.paper_name}`
    document.getElementById("modelpaper-id").innerHTML = `ID:${modelPaperData.id}`;
    document.getElementById("modelinfo-total-question").innerText = `${modelData.length}`
    document.getElementById("modelinfo-overall-performance").innerText = `${analyticsData.overall_performance}`
    document.getElementById("modelinfo-highest-scoring-student").innerText=`Id: ${analyticsData.highest_scoring_student}`
    let questionwiseavg = [];
     
    for(let i in analyticsData.Question_wise_average_score){
        if(analyticsData.Question_wise_average_score[i]!==null){

            
               document.getElementById("modelinfo-question-avg-score").insertAdjacentHTML('beforeend',`<p>${i}:${(analyticsData.Question_wise_average_score[i]*100).toFixed(2)}%</p>`);
        }

    }

    console.log(questionwiseavg)
    const modelCard = document.querySelector(".modelinfo-card")
    console.log(modelCard,"Modelcard")


//  modelinfo analytics 
    document.getElementById('model-name').innerText = `${modelPaperData.paper_name}`;
    document.getElementById('model-created-at').innerText = `${(new Date(modelPaperData.created_at).toLocaleDateString('en-US',{day:'2-digit',month:'short',year:'numeric'}))}`;
    
    document.getElementById('model-ID').innerText = `${modelId}`;
    document.getElementById('modelinfo-total-student').innerText = `${modelPaperData.total_student}`
    
    
    modelData.forEach(model => {
        const modelInfoDiv = document.createElement("div");
        modelInfoDiv.classList.add("modelinfo-meta");
        modelInfoDiv.innerHTML=`
        <span>${model.question_number}</span>
        <h2>${model.question_text}</h2><p>${model.model_answer}</p><span class="modelinfo-meta-marks">${model.max_marks}marks</span>`;
        modelCard.appendChild(modelInfoDiv);
        
    
    });

    // More Dot Button Function
    function dotBtn(event){
        if(document.getElementById("modelinfo-more").style.display !== "none"){
            document.getElementById("modelinfo-more").style.display = "none";
            threeDot.style.opacity = "1";
        }
    }
    ['dblclick'].forEach(eventType=>{
    
        document.addEventListener(eventType,dotBtn);
    })
    const threeDot = document.getElementById("modelinfo-three-dot");
    threeDot.addEventListener("click",(e)=>{
        threeDot.style.opacity = threeDot.style.opacity ==="1"?"0.5":"1";
        document.getElementById("modelinfo-more").style.display = document.getElementById("modelinfo-more").style.display==="none"? "flex":"none";
                document.addEventListener(eventType,dotBtn);
          
    })

// Delete Functionality
    const deleteModelBtn = document.getElementById("more-deleteBtn");
    deleteModelBtn.addEventListener("click", ()=>{
              document.querySelector(".confirmationOverlay").style.display = "flex"
                const DeleteDiv = document.querySelector(".confirmationDiv")
                document.querySelector(".confirmationDiv h2").innerText = `Deleting ${modelPaperData.paper_name} will permanently the model data and its associated evaluation data.`;
                DeleteDiv.style.display = "flex";
                const confirmationDelete = document.getElementById("confirmDeleteBtn")
                const confirmationCancel = document.getElementById("confirmCancel")
                confirmationDelete.addEventListener("click",async ()=>{
                    const response = await fetch(`/sessions/${sessionId}/modelpaper/${modelId}`,{
                         method:"DELETE"
                     })
                     if( await response.ok){
                         alert("Successfully Deleted")
                         document.getElementById(".confirmationOverlay").style.display="none";
                         window.location.replace(`/sessions/${sessionId}`);
                     }
                     else{
                         alert( await response.json().detail)
                     }
                    
                })
                confirmationCancel.addEventListener("click",()=>{
                    DeleteDiv.style.display = "none";
                    document.querySelector(".confirmationOverlay").style.display = "none";

                })
        
    })
    
    


    document.getElementById("modeldetailtitle").innerText=`Session-${sessionId}|Model-${modelId}`
    
}
modelinfo()