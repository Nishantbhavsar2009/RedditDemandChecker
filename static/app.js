document.addEventListener("DOMContentLoaded", () => {
    // DOM Elements
    const scanBtn = document.getElementById("scan-btn");
    const conceptInput = document.getElementById("concept-input");
    const logContainer = document.getElementById("log-container");
    const sysTime = document.getElementById("sys-time");
    
    // States
    const idleState = document.getElementById("idle-state");
    const loadingState = document.getElementById("loading-state");
    const dashboardResults = document.getElementById("dashboard-results");
    
    // Result details
    const scoreNum = document.getElementById("score-num");
    const scoreCircle = document.getElementById("score-circle");
    const scoreStatus = document.getElementById("score-status");
    const valVolume = document.getElementById("val-volume");
    const valPosts = document.getElementById("val-posts");
    const valCompetitors = document.getElementById("val-competitors");
    const demandDesc = document.getElementById("demand-desc");
    const painsList = document.getElementById("pains-list");
    const compList = document.getElementById("comp-list");
    const oppList = document.getElementById("opp-list");
    const threadsTbody = document.getElementById("threads-tbody");

    // Initialize clock
    updateClock();
    setInterval(updateClock, 1000);

    function updateClock() {
        const now = new Date();
        sysTime.textContent = now.toISOString().split('.')[0] + 'Z';
    }

    // Telemetry Log Helpers
    function clearLogs() {
        logContainer.innerHTML = "";
    }

    function addLog(message, type = "info") {
        const line = document.createElement("div");
        line.className = `log-line log-${type}`;
        
        const timestamp = new Date().toISOString().split('T')[1].substring(0, 8);
        line.textContent = `[${timestamp}] ${message}`;
        
        logContainer.appendChild(line);
        logContainer.scrollTop = logContainer.scrollHeight;
    }

    async function addLogDelay(message, type = "info", delayMs = 300) {
        return new Promise((resolve) => {
            setTimeout(() => {
                addLog(message, type);
                resolve();
            }, delayMs);
        });
    }

    // Main trigger
    scanBtn.addEventListener("click", () => {
        triggerScan();
    });

    conceptInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter") {
            triggerScan();
        }
    });

    async function triggerScan() {
        const query = conceptInput.value.trim();
        if (!query) {
            addLog("ERROR: Query parameter is empty. Cannot compile request.", "accent");
            return;
        }

        // 1. Enter Loading State
        idleState.classList.add("hidden");
        dashboardResults.classList.add("hidden");
        loadingState.classList.remove("hidden");
        
        scanBtn.disabled = true;
        scanBtn.textContent = "SCANNING...";
        
        clearLogs();
        await addLogDelay("INITIALIZING CONNECTIVITY LAYER...", "info");
        await addLogDelay("CHECKING STATUS OF TARGET REDDIT SUBREDDITS...", "info");
        await addLogDelay("CONNECTING TO r/SideProject, r/SaaS, r/startups...", "info");
        await addLogDelay(`SCRAPING THREADS MATCHING: '${query.toUpperCase()}'...`, "accent");

        try {
            // Fetch validation report
            const response = await fetch(`/api/analyze?q=${encodeURIComponent(query)}`);
            if (!response.ok) {
                throw new Error(`Server returned status ${response.status}`);
            }
            
            const data = await response.json();
            
            await addLogDelay(`SCRAPING COMPLETED: ${data.total_relevant_posts} threads collected.`, "success");
            await addLogDelay("RUNNING SEMANTIC KEYWORD METRICS...", "info");
            await addLogDelay("COMPUTING CORE AGGREGATED DEMAND SCORE...", "info");
            
            if (data.demand_explanation) {
                await addLogDelay("GEMINI AI ANALYSIS ENGAGED: Extracting pain points & competitors...", "success");
            } else {
                await addLogDelay("GEMINI AI NOT DETECTED: Utilizing local rule-based heuristics...", "info");
            }

            await addLogDelay("VALIDATION PIPELINE COMPLETED SUCCESSFULLY.", "success");
            
            // 2. Render Results
            renderResults(data, query);
            
            loadingState.classList.add("hidden");
            dashboardResults.classList.remove("hidden");
            
        } catch (error) {
            console.error("Scan failed:", error);
            addLog(`CRITICAL FAILURE: ${error.message}`, "accent");
            
            loadingState.classList.add("hidden");
            idleState.classList.remove("hidden");
        } finally {
            scanBtn.disabled = false;
            scanBtn.textContent = "INITIATE_SCAN";
        }
    }

    function renderResults(data, query) {
        // Render Score
        const score = data.demand_score;
        scoreNum.textContent = score;
        
        // Circular progress SVG logic
        // Circumference = 2 * PI * r = 2 * 3.14159 * 45 = ~282.7
        const circumference = 283;
        const offset = circumference - (score / 100) * circumference;
        scoreCircle.style.strokeDashoffset = offset;
        
        // Status mapping
        if (score >= 75) {
            scoreStatus.textContent = "HIGH DEMAND";
            scoreStatus.style.color = "var(--success-color)";
            scoreCircle.style.stroke = "var(--success-color)";
        } else if (score >= 45) {
            scoreStatus.textContent = "MODERATE DEMAND";
            scoreStatus.style.color = "var(--accent-color)";
            scoreCircle.style.stroke = "var(--accent-color)";
        } else {
            scoreStatus.textContent = "LOW DEMAND";
            scoreStatus.style.color = "var(--text-secondary)";
            scoreCircle.style.stroke = "var(--text-muted)";
        }

        // Metrics Summary
        valVolume.textContent = data.volume_level.toUpperCase();
        valPosts.textContent = data.total_relevant_posts;
        valCompetitors.textContent = data.competitors.length;

        // Qualitative explanation
        if (data.demand_explanation) {
            demandDesc.textContent = data.demand_explanation;
        } else {
            demandDesc.textContent = `Scanned ${data.total_relevant_posts} total posts related to '${query}'. The calculated demand score of ${score}/100 indicates a ${data.volume_level.toLowerCase()} volume of organic user discussions on Reddit subreddits. Analysis indicates several keyword correlations detailing issues or requests.`;
        }

        // Clear Lists
        painsList.innerHTML = "";
        compList.innerHTML = "";
        oppList.innerHTML = "";
        threadsTbody.innerHTML = "";

        // Pain Points List
        if (data.pain_points && data.pain_points.length > 0) {
            data.pain_points.forEach(pain => {
                const item = document.createElement("div");
                item.className = "pain-item";
                item.innerHTML = `
                    <p class="pain-body">"${pain.text}"</p>
                    <div class="pain-meta">
                        <span class="pain-subreddit">r/${pain.subreddit}</span>
                        <a href="${pain.permalink}" target="_blank" class="pain-link">VIEW_REDDIT_THREAD &rarr;</a>
                    </div>
                `;
                painsList.appendChild(item);
            });
        } else {
            painsList.innerHTML = `<div class="pain-item"><p class="pain-body">No explicit user pain points extracted for this query. The market could be underserved, or discussions are sparse.</p></div>`;
        }

        // Competitor List
        if (data.competitors && data.competitors.length > 0) {
            data.competitors.forEach(comp => {
                const li = document.createElement("li");
                li.textContent = comp.toUpperCase();
                compList.appendChild(li);
            });
        } else {
            compList.innerHTML = `<li>NO KNOWN COMPETITORS EXTRACTED</li>`;
        }

        // Opportunity List
        if (data.opportunities && data.opportunities.length > 0) {
            data.opportunities.forEach(opp => {
                const li = document.createElement("li");
                li.textContent = opp.toUpperCase();
                oppList.appendChild(li);
            });
        } else {
            oppList.innerHTML = `<li>NO UNIQUE OPPORTUNITIES SUGGESTED</li>`;
        }

        // Raw Threads Table
        if (data.posts_details && data.posts_details.length > 0) {
            data.posts_details.forEach(post => {
                const tr = document.createElement("tr");
                
                const relevancePercentage = Math.round(post.relevance * 100);
                let badgeClass = "";
                if (relevancePercentage >= 70) badgeClass = "rel-high";
                else if (relevancePercentage >= 40) badgeClass = "rel-med";
                
                tr.innerHTML = `
                    <td><span class="sub-tag">r/${post.subreddit}</span></td>
                    <td><a href="${post.permalink}" target="_blank" class="table-link">${escapeHtml(post.title)}</a></td>
                    <td><span class="rel-badge ${badgeClass}">${relevancePercentage}%</span></td>
                    <td>${post.num_comments}</td>
                    <td>${post.score}</td>
                `;
                threadsTbody.appendChild(tr);
            });
        } else {
            threadsTbody.innerHTML = `<tr><td colspan="5" style="text-align: center;">No scanned posts available in detail list.</td></tr>`;
        }
    }

    function escapeHtml(str) {
        return str
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }
});
