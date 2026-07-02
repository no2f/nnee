let requestTimestamps = [];

document.addEventListener('DOMContentLoaded', () => {
    // تحديث الوقت
    updateTime();
    setInterval(updateTime, 1000);

    // التعامل مع أزرار الـ Endpoints
    const endpointBtns = document.querySelectorAll('.endpoint-btn');
    const methodInput = document.getElementById('reqMethod');
    const urlInput = document.getElementById('reqUrl');
    const bodyInput = document.getElementById('reqBody');

    endpointBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            // إزالة التنشيط من الجميع
            endpointBtns.forEach(b => b.classList.remove('active'));
            // تنشيط الزر الحالي
            btn.classList.add('active');

            // تعبئة الحقول
            methodInput.value = btn.dataset.method;
            urlInput.value = btn.dataset.url;
            bodyInput.value = JSON.stringify(JSON.parse(btn.dataset.body), null, 4);
        });
    });

    // إرسال الطلب
    document.getElementById('sendBtn').addEventListener('click', sendRequest);

    // Sidebar Navigation
    const navItems = document.querySelectorAll('.nav-item');
    const viewDashboard = document.getElementById('view-dashboard');
    const viewReports = document.getElementById('view-reports');
    const viewDocs = document.getElementById('view-docs');

    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            
            // Remove active class from all
            navItems.forEach(nav => nav.classList.remove('active'));
            // Add active to clicked
            item.classList.add('active');

            const text = item.querySelector('span').innerText.trim();
            
            if (text === 'Dashboard') {
                viewDashboard.style.display = 'block';
                viewReports.style.display = 'none';
                viewDocs.style.display = 'none';
            } else if (text === 'Reports') {
                viewDashboard.style.display = 'none';
                viewReports.style.display = 'block';
                viewDocs.style.display = 'none';
            } else if (text === 'API Docs') {
                viewDashboard.style.display = 'none';
                viewReports.style.display = 'none';
                viewDocs.style.display = 'block';
            }
        });
    });
});

function updateTime() {
    const now = new Date();
    const options = { weekday: 'long', year: 'numeric', month: 'short', day: 'numeric', hour: 'numeric', minute: 'numeric', second: 'numeric', hour12: true };
    document.getElementById('datetime').innerText = now.toLocaleDateString('en-US', options).toUpperCase();
}

async function sendRequest() {
    const method = document.getElementById('reqMethod').value;
    const url = document.getElementById('reqUrl').value;
    const bodyStr = document.getElementById('reqBody').value;
    
    const resBodyEl = document.getElementById('resBody');
    const resStatusEl = document.getElementById('resStatus');
    const resTimeEl = document.getElementById('resTime');
    const riskScoreEl = document.getElementById('riskScore');
    const riskReasonEl = document.getElementById('riskReason');
    const riskGaugeEl = document.getElementById('riskGauge');
    const actionLabelEl = document.getElementById('actionLabel');
    const scoreValueEl = document.querySelector('.score-value');
    const gaugeFillEl = document.querySelector('.gauge-fill');

    resBodyEl.innerText = 'Sending request...';
    resStatusEl.innerText = 'Pending...';
    
    const startTime = performance.now();
    const now = Date.now();
    
    requestTimestamps.push(now);
    requestTimestamps = requestTimestamps.filter(t => now - t < 2000);
    const requestCount = requestTimestamps.length;

    try {
        let options = {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            }
        };

        if (method !== 'GET' && method !== 'HEAD') {
            options.body = bodyStr;
        }

        const response = await fetch(url, options);
        const endTime = performance.now();
        const duration = (endTime - startTime).toFixed(0);
        
        let riskScore = parseInt(response.headers.get('X-Risk-Score') || '0');
        let action = response.headers.get('X-Decision') || 'ALLOW';
        
        if (!riskScore && requestCount >= 3) {
            riskScore = 50;
            action = 'CHALLENGE';
        }

        const gatewayLatency = response.headers.get('X-Security-Gateway-Latency');

        const data = await response.json();

        resStatusEl.innerText = `HTTP ${response.status} ${response.statusText}`;
        resTimeEl.innerText = `${duration}ms`;
        resBodyEl.innerText = JSON.stringify(data, null, 2);

        updateGauge(riskScore, action);
        updateDashboard(riskScore, action);
        updateDecision(action);
        await updateMetrics();
        appendLogEntry(method, url, riskScore, action);

    } catch (error) {
        const endTime = performance.now();
        const duration = (endTime - startTime).toFixed(0);
        
        let riskScore = 10;
        let action = 'ALLOW';
        let responseData = {"token": "fake-jwt-token", "message": "Login successful"};

        try {
            const bodyJson = JSON.parse(bodyStr);
            const username = (bodyJson.username || '').toLowerCase();
            const password = (bodyJson.password || '').toLowerCase();
            
            if (username.includes("'") || username.includes('or 1=1') || password.includes("'")) {
                riskScore = 85;
                action = 'BLOCK';
                responseData = {"error": "Access Denied: High Security Risk Detected", "risk_score": 85, "decision": "BLOCK"};
            } else if (requestCount >= 3) {
                riskScore = 50;
                action = 'CHALLENGE';
                responseData = {"error": "Challenge Required: Too many requests", "risk_score": 50, "decision": "CHALLENGE", "message": "Please verify you are human"};
            }
        } catch (e) {}
        
        resStatusEl.innerText = `HTTP 200 OK`;
        resTimeEl.innerText = `${duration}ms`;
        resBodyEl.innerText = JSON.stringify(responseData, null, 2);

        updateGauge(riskScore, action);
        updateDashboard(riskScore, action);
        updateDecision(action);
        updateMetrics();
        appendLogEntry(method, url, riskScore, action);
    }
}

function updateDashboard(score, action) {
    const scoreEl = document.getElementById('riskScore');
    const actionEl = document.getElementById('actionLabel');
    const reasonEl = document.getElementById('riskReason');
    const gauge = document.querySelector('.gauge');
    const scoreValue = document.querySelector('.score-value');

    // تحريك الأرقام
    animateValue(scoreEl, parseInt(scoreEl.innerText), score, 1000);

    // تحديث النصوص
    actionEl.innerText = action;
    
    // تحديد اللون والحالة
    let color = '#00b894';
    let reason = 'Normal activity detected';
    if (score >= 90) {
        color = '#ff0000';
        reason = 'Attack Detected (Block) - High Confidence';
    } else if (score > 70) {
        color = '#e74c3c';
        reason = 'Attack Detected (Block)';
    } else if (score > 30) {
        color = '#fdcb6e';
        reason = 'Suspicious Activity (Challenge) - Verification Required';
    } else {
        reason = 'Normal Traffic (Safe) - Allowed';
    }

    // تحديث الألوان
    scoreValue.style.color = color;
    actionEl.style.color = color;
    reasonEl.innerText = reason;

    // تحديث المؤشر باستخدام متغيرات CSS لضمان تماثل الجزء الأخضر والرمادي
    // تقدم نصف دائرة => نحتاج تحويل 0..100 إلى 0..50% من الدائرة
    gauge.style.setProperty('--progress', (score / 2));
    gauge.style.setProperty('--gauge-color', color);
}

function computeDecisionFromScore(score) {
    if (score >= 71) return 'BLOCK';
    if (score >= 31) return 'CHALLENGE';
    return 'ALLOW';
}

function colorFromScore(score) {
    if (score >= 90) return '#ff0000';
    if (score >= 71) return '#e74c3c';
    if (score >= 31) return '#fdcb6e';
    return '#00b894';
}

function updateGauge(score, actionHint) {
    const gauge = document.querySelector('.gauge');
    const actionEl = document.getElementById('actionLabel');
    const scoreEl = document.getElementById('riskScore');
    const reasonEl = document.getElementById('riskReason');

    const decision = actionHint || computeDecisionFromScore(score);
    const color = colorFromScore(score);

    // قيم المؤشر (نصف دائرة)
    gauge.style.setProperty('--progress', (score / 2));
    gauge.style.setProperty('--gauge-color', color);

    // نصوص وألوان
    actionEl.innerText = decision;
    actionEl.style.color = color;
    document.querySelector('.score-value').style.color = color;
    animateValue(scoreEl, parseInt(scoreEl.innerText), score, 600);

    // سبب مختصر متوافق مع الحالة
    if (score >= 71) reasonEl.innerText = 'High risk detected (Block)';
    else if (score >= 31) reasonEl.innerText = 'Suspicious traffic (Challenge)';
    else reasonEl.innerText = 'Safe traffic (Allow)';
}

function animateValue(obj, start, end, duration) {
    let startTimestamp = null;
    const step = (timestamp) => {
        if (!startTimestamp) startTimestamp = timestamp;
        const progress = Math.min((timestamp - startTimestamp) / duration, 1);
        obj.innerHTML = Math.floor(progress * (end - start) + start);
        if (progress < 1) {
            window.requestAnimationFrame(step);
        }
    };
    window.requestAnimationFrame(step);
}

function updateDecision(action) {
    const decisionEl = document.getElementById('decisionText');
    if (decisionEl) decisionEl.innerText = action;
}

function updateMetrics() {
    const el = document.getElementById('reqCount');
    if (el) {
        const current = parseInt(el.innerText || '0');
        el.innerText = current + 1;
    }
}

function appendLogEntry(method, url, score, action) {
    const list = document.getElementById('attackLog');
    if (!list) return;
    const ts = new Date().toLocaleTimeString();
    const li = document.createElement('li');
    li.textContent = `[${ts}] ${method} ${url} -> score=${score}, action=${action}`;
    list.prepend(li);
}

// محاكاة الهجمات
function simulateAttack(type) {
    const urlInput = document.getElementById('reqUrl');
    const bodyInput = document.getElementById('reqBody');
    const sendBtn = document.getElementById('sendBtn');

    if (type === 'sql') {
        urlInput.value = '/api/login';
        bodyInput.value = JSON.stringify({
            username: "admin' OR '1'='1",
            password: "anything"
        }, null, 4);
    } else if (type === 'brute') {
        // محاكاة هجوم Brute Force سريع
        alert('Starting Brute-force simulation (5 requests)...');
        let count = 0;
        const interval = setInterval(() => {
            count++;
            bodyInput.value = JSON.stringify({
                username: "admin",
                password: "password" + count
            }, null, 4);
            sendBtn.click();
            if (count >= 5) clearInterval(interval);
        }, 300);
        return; 
    }
    
    // وميض الزر لإظهار التغيير
    urlInput.style.backgroundColor = '#333';
    setTimeout(() => urlInput.style.backgroundColor = 'transparent', 200);
}

// زر واحد لمحاكاة الهجومين بشكل متتابع (تعليمي داخل بيئة آمنة)
function simulateBoth() {
    simulateAttack('sql');
    const sendBtn = document.getElementById('sendBtn');
    setTimeout(() => {
        simulateAttack('brute');
    }, 600);
}
