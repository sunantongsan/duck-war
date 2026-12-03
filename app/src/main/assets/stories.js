// Parallel passages retain the source order in both languages.
const stories = [
  {
    id: 'mirror', ref: 'MN 61', source: 'Ambalaṭṭhikarāhulovāda Sutta',
    url: 'https://www.dhammatalks.org/suttas/MN/MN61.html',
    short: [0, 2], color: 'jade',
    th: { title: 'กระจกของพระราหุล', theme: 'สัจจะ', hint: 'เมื่อคำพูดของเรากำลังจะทำร้ายใคร',
      cues: ['ความจริง ซื่อสัตย์ โกหก', 'อยากพูดดี กลัวพูดทำร้ายเพื่อน', 'ทบทวนสิ่งที่ทำ สำนึกผิด คำพูด ก่อนพูด'],
      lines: [
        'เย็นวันหนึ่ง พระราหุลเตรียมน้ำล้างพระบาทไว้รับพระพุทธเจ้า น้ำที่เหลืออยู่ก้นภาชนะกลายเป็นบทเรียนเรื่องการพูดความจริง',
        'พระพุทธเจ้าทรงเทน้ำนั้นทิ้ง แล้วคว่ำภาชนะลง ทรงสอนให้พระราหุลระวังการจงใจพูดเท็จ แม้ในเวลาเล่นสนุก',
        'จากนั้นทรงยกกระจกมาเปรียบ คนส่องกระจกเพื่อดูตัวเองฉันใด เราก็ตรวจดูความคิด คำพูด และการกระทำได้ฉันนั้น ทั้งก่อนทำ ขณะทำ และหลังทำ',
        'หากกำลังพูดแล้วเห็นว่าคำนั้นเบียดเบียนตนเองหรือผู้อื่น ก็หยุดได้ หากพูดไปแล้ว จงยอมรับกับผู้รู้ และฝึกระวังในคราวหน้า'
      ]},
    en: { title: 'A Mirror for Rāhula', theme: 'Truthfulness', hint: 'When a word might hurt someone',
      cues: ['truth honesty lie lying', 'regret speaking harshly words hurt my friend', 'reflect before speaking actions'],
      lines: [
        'One evening, Rahula set out water for the Buddha to wash his feet. The little water left in the bowl became a lesson in telling the truth.',
        'The Buddha tipped out the water and turned the bowl upside down. He taught Rahula to take deliberate lies seriously, even a lie told as a joke.',
        'Then came the image of a mirror. Just as we look into one to see ourselves, we can examine a thought, a word or a deed before, during and after it.',
        'If you notice that your words are causing harm, you can stop. If the words are already spoken, acknowledge the harm to a wise person and take care next time.'
      ]}
  }, {
    id: 'arrow', ref: 'SN 36.6', source: 'Salla Sutta',
    url: 'https://www.dhammatalks.org/suttas/SN/SN36_6.html',
    short: [1, 2], color: 'clay',
    th: { title: 'ลูกศรสองดอก', theme: 'รู้ทันใจ', hint: 'เมื่อความเจ็บครั้งเดียวกลายเป็นความทุกข์ซ้ำ',
      cues: ['ทุกข์ เสียใจ เศร้า เครียด เจ็บปวด', 'คิดซ้ำ ฟุ้งซ่าน ใจเจ็บ ไม่สบายใจ', 'รับมือความทุกข์ ความรู้สึก เจ็บกาย'],
      lines: [
        'พระพุทธเจ้าทรงชวนภิกษุพิจารณาว่า ทั้งผู้ที่ได้ฝึกใจและผู้ที่ยังไม่ได้ฝึก ต่างก็พบความเจ็บปวด แล้วอะไรทำให้ประสบการณ์ของทั้งสองต่างกัน',
        'ลองนึกถึงคนที่ถูกลูกศรดอกหนึ่ง แล้วถูกยิงซ้ำอีกดอก ความเจ็บทางกายเปรียบเหมือนดอกแรก ความคร่ำครวญที่ตามมาทำให้ใจเจ็บเพิ่ม เหมือนถูกลูกศรดอกที่สอง',
        'ส่วนผู้ที่ฝึกใจ เมื่อความเจ็บเกิดขึ้นก็รู้ว่ากำลังเจ็บ ความเจ็บกายยังมีอยู่ แต่ใจไม่ต้องถูกยิงซ้ำด้วยความคร่ำครวญ',
        'พระสูตรยังชวนให้มองเห็นว่า ความรู้สึกทั้งสุขและทุกข์ล้วนเกิดขึ้นแล้วดับได้ การรู้จักความรู้สึกเช่นนี้ช่วยให้เราไม่ยึดมันไว้'
      ]},
    en: { title: 'The Second Arrow', theme: 'Meeting pain', hint: 'When one hurt becomes two',
      cues: ['sad suffering pain worry anxious stress heartbreak', 'grief hurting upset replaying painful feelings', 'sorrow overwhelmed by distress'],
      lines: [
        'The Buddha asked the monks to consider a puzzle. A person trained in the teaching feels pain. So does an untrained person. What difference does the training make?',
        'Imagine being struck by an arrow, then by another. The first wound stands for bodily pain. The grief that piles up around the pain is like a second wound.',
        'A trained disciple can feel the first wound fully. The body still hurts, yet the mind need not be pierced again by lament.',
        'The discourse also invites us to notice how feelings arise and pass. Seeing this in pleasant moments as well as painful ones loosens our hold on them.'
      ]}
  }, {
    id: 'lute', ref: 'AN 6.55', source: 'Soṇa Sutta',
    url: 'https://www.dhammatalks.org/suttas/AN/AN6_55.html',
    short: [0, 2], color: 'ochre',
    th: { title: 'สายพิณของพระโสณะ', theme: 'ความเพียร', hint: 'เมื่อยิ่งพยายาม กลับยิ่งเหนื่อยใจ',
      cues: ['เหนื่อย ท้อ หมดไฟ พยายามหนักเกินไป', 'สมดุล พอดี ความเพียร ฝืน ขี้เกียจ', 'อยากยอมแพ้ งานหนัก พัก'],
      lines: [
        'พระโสณะตั้งใจปฏิบัติอย่างยิ่ง แต่ยังไม่พบความหลุดพ้น ท่านเริ่มคิดว่าอาจกลับไปใช้ชีวิตที่บ้านและทำบุญที่นั่น',
        'พระพุทธเจ้าทรงถามถึงพิณที่พระโสณะเคยเล่น สายที่ขึงตึงเกินไปให้เสียงดีหรือ และถ้าปล่อยให้หย่อนเกินไปเล่า พระโสณะรู้คำตอบจากมือของท่านเอง',
        'พิณจะบรรเลงได้เมื่อปรับสายพอดี ความเพียรก็เช่นกัน ตึงเกินไปทำให้ใจฟุ้ง หย่อนเกินไปทำให้เกียจคร้าน',
        'พระโสณะนำคำสอนนี้ไปปรับความเพียรของตน ท่านยังคงปฏิบัติอย่างตั้งใจ และต่อมาก็บรรลุความหลุดพ้นที่แสวงหา'
      ]},
    en: { title: 'Soṇa and the Lute', theme: 'Balanced effort', hint: 'When trying harder leaves you weary',
      cues: ['tired burning out burnout exhausted hard work', 'balance effort lazy disciplined giving up', 'strained striving practice rest'],
      lines: [
        'Sona had given himself to practice, yet freedom still seemed beyond reach. He began to wonder whether he might return home and do good there.',
        'The Buddha asked about the lute Sona used to play. Could he make music with the strings drawn too tight? What if they hung loose? Sona knew the answer from his own hands.',
        'A lute sings when its strings are in tune. With effort, too, there is a balance. Straining stirs up restlessness. Letting effort slacken gives laziness room.',
        'Sona adjusted his practice. He kept going with steady attention and in time found the freedom he had been seeking.'
      ]}
  }
];
if (typeof module !== 'undefined') module.exports = stories;
