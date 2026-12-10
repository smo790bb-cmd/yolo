const pages = {
  dashboard: "مرحباً بك في وعي سيبراني",
  basics: "أساسيات الأمن السيبراني",
  attacks: "الهجمات الإلكترونية الشائعة",
  password: "أداة فحص أمان كلمات المرور",
  phishing: "التوعية بالتصيد الاحتيالي",
  tips: "العادات والنصائح الأمنية",
  quiz: "الاختبار التفاعلي"
};

function showPage(id) {
  document.querySelectorAll(".page").forEach(p => p.classList.toggle("active", p.id === id));
  document.querySelectorAll(".nav-link").forEach(b => b.classList.toggle("active", b.dataset.page === id));
  document.getElementById("pageTitle").textContent = pages[id] || "وعي سيبراني";
  window.scrollTo({top:0, behavior:"smooth"});
}
document.querySelectorAll("[data-page]").forEach(b => b.addEventListener("click", () => showPage(b.dataset.page)));
document.querySelectorAll("[data-go]").forEach(el => el.addEventListener("click", () => showPage(el.dataset.go)));

// فحص كلمة المرور محلياً داخل المتصفح فقط.
const passwordInput = document.getElementById("passwordInput");
const requirements = [
  ["lengthCheck", p => p.length >= 12, "12 حرفاً على الأقل"],
  ["upperCheck", p => /[A-Z]/.test(p), "حرف كبير باللغة الإنجليزية (A–Z)"],
  ["lowerCheck", p => /[a-z]/.test(p), "حرف صغير باللغة الإنجليزية (a–z)"],
  ["numberCheck", p => /[0-9]/.test(p), "رقم واحد على الأقل (0–9)"],
  ["symbolCheck", p => /[^A-Za-z0-9]/.test(p), "رمز خاص واحد على الأقل"]
];
passwordInput.addEventListener("input", () => {
  const p = passwordInput.value;
  let score = 0;
  requirements.forEach(([id, test, label]) => {
    const ok = test(p); if (ok) score++;
    const item = document.getElementById(id);
    item.classList.toggle("pass", ok);
    item.textContent = (ok ? "✓ " : "○ ") + label;
  });
  const percent = p.length ? score * 20 : 0;
  document.getElementById("strengthBar").style.width = percent + "%";
  const names = ["لم يتم الفحص", "ضعيفة جداً", "ضعيفة", "متوسطة", "جيدة", "قوية"];
  document.getElementById("strengthLabel").textContent = p.length ? names[score] : names[0];
});
document.getElementById("togglePassword").addEventListener("click", () => {
  const show = passwordInput.type === "password";
  passwordInput.type = show ? "text" : "password";
  document.getElementById("togglePassword").textContent = show ? "◎" : "◉";
});

// رسائل تدريبية افتراضية للتوعية بالتصيد الاحتيالي.
const emails = [
  {
    sender:"دعم الحسابات",
    address:"security-check@example.invalid",
    subject:"مهم: تحقّق من حسابك الآن",
    body:"سيتم إيقاف حسابك اليوم. اضغط على الرابط أدناه وأدخل كلمة المرور للمحافظة على نشاط حسابك.",
    link:"https://example.invalid/verify-account",
    phishing:true,
    reason:"هذه الرسالة تستخدم أسلوب الاستعجال وتهدد بإيقاف الحساب، كما تطلب كلمة المرور عبر رابط غير متوقع. لا تضغط على الرابط."
  },
  {
    sender:"إشعارات تقنية الجامعة",
    address:"it-help@example.invalid",
    subject:"مساحة صندوق بريدك ممتلئة",
    body:"قد يتوقف بريدك عن استقبال الرسائل. سجّل الدخول فوراً عبر هذا الرابط غير المعروف لزيادة مساحة التخزين.",
    link:"https://example.invalid/mailbox",
    phishing:true,
    reason:"الرابط غير المتوقع والضغط لاتخاذ إجراء سريع علامتان تحذيريتان. تحقق من الإشعار عبر قناة الدعم التقني الرسمية في الجامعة."
  },
  {
    sender:"تحديثات المكتبة",
    address:"updates@library.example.invalid",
    subject:"إعلان عن أوقات الدوام الجديدة",
    body:"تم تحديث جدول المكتبة. يمكنك الاطلاع على الإعلان من خلال زيارة الموقع الرسمي للمكتبة باستخدام الرابط المحفوظ لديك.",
    link:"لا يوجد رابط مباشر لتسجيل الدخول",
    phishing:false,
    reason:"هذا المثال لا يطلب بيانات الدخول ولا يضغط عليك لفتح رابط مجهول. ومع ذلك، تحقّق دائماً من الرسائل غير المتوقعة عبر مصدر مستقل."
  }
];
let emailIndex = 0, emailAnswered = false;
function renderEmail() {
  const e = emails[emailIndex]; emailAnswered = false;
  ["mailSender","mailAddress","mailSubject","mailBody","mailLink"].forEach((id,i) => {
    document.getElementById(id).textContent = [e.sender,e.address,e.subject,e.body,e.link][i];
  });
  const fb = document.getElementById("phishFeedback");
  fb.className = "feedback";
  fb.textContent = "اختر إجابتك لمعرفة التفسير.";
  document.getElementById("nextMail").textContent =
    emailIndex === emails.length - 1 ? "إعادة الأمثلة من البداية ↻" : "المثال التالي ←";
}
function answerEmail(userSaysPhishing) {
  if (emailAnswered) return;
  emailAnswered = true;
  const e = emails[emailIndex], correct = userSaysPhishing === e.phishing;
  const fb = document.getElementById("phishFeedback");
  fb.className = "feedback " + (correct ? "correct" : "incorrect");
  fb.textContent = (correct ? "إجابة صحيحة! " : "ليست الإجابة الصحيحة. ") + e.reason;
}
document.getElementById("phishBtn").addEventListener("click", () => answerEmail(true));
document.getElementById("safeBtn").addEventListener("click", () => answerEmail(false));
document.getElementById("nextMail").addEventListener("click", () => {
  emailIndex = (emailIndex + 1) % emails.length;
  renderEmail();
});
renderEmail();

// متابعة التقدم في قائمة العادات الأمنية.
const tipChecks = [...document.querySelectorAll(".tip-item input")];
function updateTips() {
  const count = tipChecks.filter(c => c.checked).length;
  document.getElementById("tipsProgress").textContent = `أكملت ${count} من أصل ${tipChecks.length} عادات أمنية`;
  document.getElementById("tipsBar").style.width = (count / tipChecks.length * 100) + "%";
}
tipChecks.forEach(c => c.addEventListener("change", updateTips));

// اختبار تفاعلي من خمسة أسئلة.
const questions = [
  {
    q:"ماذا تعني السرية في مجال الأمن السيبراني؟",
    a:["إتاحة المعلومات في جميع الأوقات","السماح للأشخاص المصرّح لهم فقط بالوصول إلى المعلومات","السماح لأي شخص بتغيير المعلومات","جعل جميع البيانات متاحة للعامة"],
    correct:1,
    why:"تحمي السرية المعلومات من الوصول غير المصرّح به."
  },
  {
    q:"ما العلامة التحذيرية الشائعة في رسائل التصيد الاحتيالي؟",
    a:["استخدام رابط محفوظ ومعروف","طلب مستعجل لفتح رابط غير مألوف","وجود مستند عادي دون طلب أي إجراء","رسالة من جهة تم التحقق منها عبر قناة رسمية"],
    correct:1,
    why:"الاستعجال والروابط غير المألوفة من أبرز علامات رسائل التصيد الاحتيالي."
  },
  {
    q:"ما الهدف الأساسي من تحديثات أمان البرامج؟",
    a:["إصلاح الثغرات وتحسين مستوى الحماية","مشاركة كلمة المرور","تعطيل النسخ الاحتياطي","جعل جميع الملفات متاحة للعامة"],
    correct:0,
    why:"تعمل التحديثات غالباً على إصلاح نقاط الضعف الأمنية ومشكلات البرامج الأخرى."
  },
  {
    q:"أي الممارسات التالية أكثر أماناً عند اختيار كلمة المرور؟",
    a:["استخدام كلمة المرور نفسها في جميع الحسابات","استخدام تاريخ الميلاد","استخدام كلمة مرور طويلة وفريدة لكل حساب","مشاركة كلمات المرور مع الأصدقاء"],
    correct:2,
    why:"تقلل كلمات المرور الفريدة من أثر اختراق أحد الحسابات على بقية الحسابات."
  },
  {
    q:"ماذا يعني التوافر في مثلث أمن المعلومات؟",
    a:["إخفاء البيانات دائماً عن صاحبها","بقاء البيانات دقيقة دائماً","إمكانية الوصول إلى الأنظمة والبيانات عند حاجة المستخدمين المصرّح لهم","عدم انتهاء صلاحية كلمات المرور"],
    correct:2,
    why:"يعني التوافر ضمان الوصول الموثوق إلى الأنظمة والمعلومات عند الحاجة."
  }
];
let qIndex = 0, answers = Array(questions.length).fill(null);
const letters = ["أ","ب","ج","د"];

function renderQuestion() {
  const q = questions[qIndex];
  document.getElementById("questionCounter").textContent = `السؤال ${qIndex+1} من ${questions.length}`;
  document.getElementById("quizPercent").textContent = `${Math.round((qIndex+1)/questions.length*100)}٪`;
  document.getElementById("quizBar").style.width = `${(qIndex+1)/questions.length*100}%`;
  document.getElementById("questionText").textContent = q.q;
  const opts = document.getElementById("answerOptions");
  opts.innerHTML = "";
  q.a.forEach((answer,i) => {
    const b = document.createElement("button");
    b.className = "answer-option" + (answers[qIndex]===i ? " selected" : "");
    b.innerHTML = `<span class="option-letter"></span><span></span>`;
    b.querySelector(".option-letter").textContent = letters[i];
    b.querySelector("span:last-child").textContent = answer;
    b.addEventListener("click", () => { answers[qIndex]=i; renderQuestion(); });
    opts.appendChild(b);
  });
  document.getElementById("prevQuestion").disabled = qIndex === 0;
  document.getElementById("nextQuestion").textContent =
    qIndex === questions.length-1 ? "إنهاء الاختبار ✓" : "السؤال التالي ←";
  document.getElementById("quizResult").hidden = true;
  document.getElementById("restartQuiz").hidden = true;
}
document.getElementById("prevQuestion").addEventListener("click", () => {
  if(qIndex>0){qIndex--;renderQuestion();}
});
document.getElementById("nextQuestion").addEventListener("click", () => {
  if (answers[qIndex] === null) {
    const result = document.getElementById("quizResult");
    result.hidden = false;
    result.textContent = "يرجى اختيار إجابة قبل الانتقال إلى السؤال التالي.";
    return;
  }
  if(qIndex < questions.length-1){qIndex++;renderQuestion();return;}
  const score = answers.reduce((sum,a,i)=>sum+(a===questions[i].correct?1:0),0);
  const result = document.getElementById("quizResult");
  result.hidden = false;
  const evaluation = score>=4 ? "أحسنت! أداء ممتاز." : score>=3 ? "جهد جيد! واصل التعلّم." : "واصل التعلّم وحاول مرة أخرى.";
  result.innerHTML = `<strong>${score} من ${questions.length}</strong><b>${evaluation}</b><p>أجبت إجابة صحيحة عن ${score} أسئلة. راجع الوحدات التعليمية وحاول مرة أخرى لتحسين نتيجتك.</p>`;
  document.getElementById("restartQuiz").hidden = false;
  document.getElementById("nextQuestion").disabled = true;
});
document.getElementById("restartQuiz").addEventListener("click", () => {
  qIndex=0;
  answers=Array(questions.length).fill(null);
  document.getElementById("nextQuestion").disabled = false;
  renderQuestion();
});
renderQuestion();
