const translations = {
  en: {home:"⌂ Home",about:"About Us",courses:"Courses",teachers:"Teachers",schedule:"Schedule",fees:"Fees",contact:"Contact",join:"🎓 Join Now"},
  my: {home:"⌂ ပင်မစာမျက်နှာ",about:"ကျွန်ုပ်တို့အကြောင်း",courses:"သင်တန်းများ",teachers:"ဆရာ/ဆရာမများ",schedule:"အချိန်ဇယား",fees:"သင်တန်းကြေး",contact:"ဆက်သွယ်ရန်",join:"🎓 သင်တန်းအပ်ရန်"},
  zh: {home:"⌂ 首页",about:"关于我们",courses:"课程",teachers:"教师",schedule:"课程时间",fees:"学费",contact:"联系我们",join:"🎓 立即报名"}
};
function setLanguage(lang) {
  document.querySelectorAll("[data-i18n]").forEach(el => {
    const key = el.dataset.i18n;
    if (translations[lang] && translations[lang][key]) el.textContent = translations[lang][key];
  });
  localStorage.setItem("nobleStarLanguage", lang);
}
document.addEventListener("DOMContentLoaded", () => {
  const saved = localStorage.getItem("nobleStarLanguage");
  if (saved) setLanguage(saved);
});
