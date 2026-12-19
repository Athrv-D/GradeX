// const topModels = document.getElementById("session-top-model-paper")

// if(topModels){
//     topModels.addEventListener("click",(e)=>{
//         const topModelsScreen = document.getElementById("topModelsModal")
//         if(topModelsScreen){
//             topModelsScreen.style.display = "normal"
//         }
//     })
// }
const sessionAll = async ()=>{
    const response = await fetch("http://127.0.0.1:8000/sessions/view");
    const sessions = await response.json();
    const sessionList = document.querySelector(".session-list");
    console.log(sessions);
    sessions.forEach(session => {
        const date  = new Date(session.saved_at);
        const today = new Date()
        const differenceInMs = today-date;
        const msInDay = 24*60*60*1000;
        const dayAgo = Math.floor(differenceInMs/msInDay)
        if(dayAgo===0){
            finalago = "Last evaluated Today."
        }
        else if(dayAgo===1){
            finalago= "Last evaluated 1 day ago"
        }
        else{
            finalago = `Last evaluated ${dayAgo} days ago`;
        }
        const formatted  = "Created " + new Date(session.created_at).toLocaleDateString('en-US',{
            month:'short',
            day:'2-digit',
            year:'numeric'
        })
        const card = document.createElement('article')
        card.classList.add("session-card")
        console.log(session)
        card.innerHTML = `
        <div class="session-card-header">
        <div class="session-card-icon"></div>
        <div>
        <h3>${session.session_name}</h3>
        <span>${formatted}</span>
        </div>
        </div>
        <div class="session-meta">
        <span>${session.model_paper} Model Papers</span>
        <span>${session.total_student} Students</span>
        </div>
        <div class="session-footer"><span>${finalago}</span> <br> <a href="/sessions/${session.id}">Open Session →</a>
        </div>
        `;
        sessionList.appendChild(card)

    });
}
const sessionPage = document.getElementsByClassName('session-page')
console.log(sessionPage)
if(sessionPage){
    console.log("hello")

    sessionAll()
}

const sessionOne  = async()=>{
    const sessionId = document.body.dataset.sessionId;
    const modelList = document.querySelector('.model-list')
    const response = await fetch(`http://127.0.0.1:8000/sessions/view/${sessionId}`)
    const data = await response.json()
    console.log(data)
    
    const sessionAnalytics = await fetch(`http://127.0.0.1:8000/analytics/${sessionId}`)
    const analyticsData = await sessionAnalytics.json()
    const modelPapers = await fetch(`http://127.0.0.1:8000/sessions/${sessionId}/modelpaper`)
    console.log(analyticsData)
    const modelData = await modelPapers.json()
    console.log(modelData)
    const dateInMs = 24*60*60*1000
    const topModelsList = document.getElementById("topModelsList");
    let sortedModel = []
    const filterModelDate = new Map()
    
    for(const model of modelData) {
        const card = document.createElement("article")
        card.classList.add("model-card")
        const date = new Date(model.created_at)
        const finalago = Math.floor(((new Date())-date)/dateInMs)
        const formatted = date.toLocaleDateString('en-US',{
            day:"2-digit",
            month:"short",
            year:"numeric"
        })
        filterModelDate.set(formatted,1+filterModelDate.get(formatted,0));

    const modelAnalytics =  async() => {const response =  await fetch(`http://127.0.0.1:8000/analytics/${sessionId}/${model.id}`); 
    
    if(!response.ok) throw new Error("Network response was not ok");
        return await response.json()}
        // Top models card rendering
        // const topCard = document.createElement("article")
        // topCard.classList.add("topModels-card");
        // topCard.innerHTML = `<div class=topModels-card-header> <h3>${model.paper_name}</h3> <span>Created at:${formatted}`
        
        const modelAnalyticsData = await modelAnalytics()
        console.log("modelanalytics",modelAnalyticsData)
      
        sortedModel.push([modelAnalyticsData.overall_performance,model.id,model.paper_name,formatted])
        console.log(sortedModel)

        
        card.innerHTML = `<div class="model-card-header">
        <div>
        <h3>${model.paper_name}</h3><span>${formatted}</span>
        <span>Model ID:${model.id}</span>
        </div>
        </div>
        <div class="model-meta"><span>Total Student: ${model.total_student}</span><span>Average Performance: ${modelAnalyticsData.overall_performance}</span>
        </div>
        <div class=model-footer>
        <span>Last evaluated: ${finalago} ${finalago<=1?"day ago":"days ago"}</span>
        <a href="${sessionId}/models/${model.id}">Open Model--> </a>
        </div>`;
        modelList.appendChild(card)
        
    };
    console.log(filterModelDate)
      sortedModel.sort((a,b)=>parseInt(b[0])-parseInt(a[0]))
                while(sortedModel.length>0){
                   let [avg_score, id, papername , fdate] = sortedModel.shift()
                       const topCard = document.createElement("article");
        topCard.classList.add("topModels-card");
        topCard.innerHTML = `<div class="topModels-card-header"> <h3>${papername}</h3> <span>Created at:${fdate}</span> <a href="${sessionId}/models/${id}"> Open --> </a></div> <div class="topModels-meta-card"> <span id="topModels-card-id"><b>ID:${id}</b></span><span id="topModels-card-avg">Average Score: ${avg_score}</span></div>`;
        topModelsList.appendChild(topCard);

                
            }
    
    const sessionDetailTitle = document.getElementById('sessiondetailtitle')
    if(sessionDetailTitle){
        sessionDetailTitle.innerText = `session-${sessionId}`
    }
    const date = new Date(analyticsData.created_at)
    const formatted = date.toLocaleDateString('en-US',{
        month:'short',
        year:'numeric',
        day:'2-digit'
        
    })
    document.getElementById('session-name').innerText = analyticsData.session_name
    document.getElementById('session-created-at').innerText = formatted
    document.getElementById('session-ID').innerText = analyticsData.session_id
    document.getElementById('session-model-papers').innerText = analyticsData.total_model_paper
    document.getElementById('session-total-student').innerText=analyticsData.total_student_evaluated
    document.getElementById('session-highest-scoring-student').innerText = `Student Id :${analyticsData.highest_scoring_student['student_id']} | From Model : ${analyticsData.highest_scoring_student['From_model_paper']}`
    document.getElementById('session-top-model-paper').innerText = analyticsData.top_performing_model_paper
    document.getElementById('session-top-model-paper').addEventListener("click",(e)=>{
        console.log("clickeddd")
        const topModelsScreen = document.getElementById("topModelsModal");
        topModelsScreen.style.display = "flex";
        // document.body.style.backdropFilter="blur(200px)"
        const topModelScreenButton = document.querySelector(".closeTopModels");
        topModelScreenButton.addEventListener("click",(e)=>{
            console.log("clicked")
            topModelsScreen.style.display="none";
        })
    })

    document.getElementById('session-low-model-paper').innerText = analyticsData.lowest_performing_model_paper
    document.getElementById('session-overall-performance').innerText = `${analyticsData.overall_session_performance}%`;
}
const sessionDetailTitle = document.getElementById('sessiondetailtitle')
if(sessionDetailTitle){
    sessionOne()
}   
