const story = [
  {
    ja: "「オーツミルク」と言うと、注文が変わる。いったい何が起きたんでしょう？",
    en: "You say “oat milk.” Your cup changes. What the hell just happened?",
    ar: "تقول «حليب الشوفان»، فيتغيّر كوبك. ما الذي حدث بحقّ الجحيم؟",
  },
  {
    link: { label: "Silero VAD", href: "https://github.com/snakers4/silero-vad" },
    ja: "まず、人が話しているところを聞き分けます。隣のテーブルでスプーンが鳴っても、勝手にカプチーノを頼まれたら困りますからね。その番人が",
    en: "First we listen for the parts where you’re actually talking. That way a clink from the next table doesn’t get to order a cappuccino. The bouncer at the door is",
    ar: "في البداية نلتقط اللحظات التي تتكلّم فيها، حتى لا يطلب صوت ملعقة من الطاولة المجاورة كوب كابتشينو. اسم حارس الباب هو",
  },
  {
    link: { label: "Qwen Audio Jev-Tiny", href: "https://huggingface.co/FunAudioLLM/Qwen-Audio-3.1-Jev-Tiny" },
    ja: "声を聞いて、画面のメニューから選ぶのが",
    en: "Next, a model listens to your voice and picks from the choices on screen. A clear match updates your cup. If it’s stumped, you get another shot. The model is",
    ar: "بعدها يستمع نموذج إلى صوتك ويختار من القائمة على الشاشة. إذا فهم طلبك بوضوح، يتغيّر كوبك. وإذا احتار، عندك محاولة ثانية. اسم النموذج هو",
  },
  {
    link: { label: "Whisper", href: "https://github.com/openai/whisper" },
    ja: "日本語の注文では、言葉を聞き分ける助っ人がいます。その声と選択肢を照らし合わせる前に、耳を貸してくれるのが",
  },
  {
    ja: "どちらもMLXで、このAppleシリコン搭載のMac上で動きます。ここまでやって、肝心のコーヒーはまだ淹れられません。",
    en: "MLX runs the model right on the Apple Silicon Mac hosting the café. This whole damn thing still can’t make you a real coffee.",
    ar: "يشغّل MLX النموذج على جهاز Mac بمعالج Apple Silicon يستضيف المقهى. وبعد كل هذا، الجهاز اللعين ما زال عاجزًا عن تحضير فنجان قهوة حقيقي.",
  },
];

export function showDeveloperPanel(language, labels) {
  const dialog = document.getElementById("dev-dialog");
  const paragraphs = story.filter((part) => part[language]).map((part) => {
    const paragraph = document.createElement("p");
    paragraph.textContent = part[language];
    if (part.link) {
      const link = document.createElement("a");
      link.href = part.link.href;
      link.textContent = part.link.label;
      link.lang = "en";
      link.dir = "ltr";
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      if (language === "ja") paragraph.append(link, "です。");
      else paragraph.append(" ", link, ".");
    }
    return paragraph;
  });

  document.getElementById("dev-title").textContent = labels.howItWorks;
  document.getElementById("dev-close").textContent = labels.close;
  document.getElementById("dev-copy").replaceChildren(...paragraphs);
  dialog.showModal();
  dialog.scrollTop = 0;
}
