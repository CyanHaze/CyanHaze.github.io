---
permalink: /
title: "About Me"
author_profile: true
redirect_from: 
  - /about/
  - /about.html
---


Hi! I am a third-year undergraduate student at Zhejiang University (ZJU), majoring in Mechanical Engineering. **I am seeking Ph.D. opportunities for Fall 2028 and would be glad to connect about research and potential collaborations.**

My research interests lie in robot learning, dexterous manipulation and representation learning. I am particularly interested in how visual and physical representations can support generalizable robot manipulation in the real world.

Since Nov 2026, I have been a research intern at [Kinetix AI](https://www.kinetixai.tech/en) & [HKU MMLab](https://mmlab.hk/), supervised by Prof. [Ping Luo](http://luoping.me/). Currently, I am working on 3D vision-based dexterous hand grasping under the supervision of Prof. [Hao Chen](https://stan-haochen.github.io/). Besides robotics, I have a long-standing interest in mathematics and am currently exploring Lean 4 and formal verification.

Outside of academics, I have a passion for music, especially the genres of Math-Rock, Post-Rock, Midwest Emo and Fusion Jazz. I aspire to form a band in the future and create my own music. I also enjoy reading novels and watching films during my leisure time. Bi Gan and Nolan are my favorite directors. Welcome to follow my CC98 account [BinaryRock@CC98](https://www.cc98.org/user/id/778349)(ZJU network required) for more updates about me!

Here are my answers to the questions of Chu Kochen,
- What have you come to ZJU for?
  To learn, to explore, to live, and to love.
- What kind of person will you become after graduation?
  Perhaps a researcher, an engineer, or a musician—or a blend of all three. Regardless of the title, I strive to become a better version of myself. I leave this question open for the future me to answer.

Education
======
- B.Eng. in Mechanical Engineering, Zhejiang University (2024 - Present)

# Research Experience

<div class="research-experience">
{% for entry in site.data.research_experience %}
  <article class="research-experience__entry">
    <img class="research-experience__logo" src="{{ '/images/ResearchExperience/' | append: entry.logo | relative_url }}" alt="" loading="lazy">
    <div>
      <h2><a href="{{ entry.url }}">{{ entry.lab | escape }}</a> <span>· {{ entry.institution | escape }}</span></h2>
      <div class="research-experience__meta">
        <span>Research Intern with <a href="{{ entry.advisor_url }}">Prof. {{ entry.advisor }}</a></span>
        <span>{{ entry.period }}</span>
      </div>
      {% if entry.description %}<p>{{ entry.description }}</p>{% endif %}
    </div>
  </article>
{% endfor %}
</div>

# Selected Publications

**Coming Soon**

Selected Projects
======
<div style="border: 1px solid #e0e0e0; border-radius: 10px; padding: 20px 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); margin-top: 16px; margin-bottom: 32px;">
  <div style="display: flex; gap: 20px; align-items: flex-start; flex-wrap: wrap;">
    <div style="flex: 0 1 220px; max-width: 100%;">
      <a href="/projects/doin-it-right/">
        <img src="/projects/doin-it-right/assets/cover.jpg" alt="Doin' it Right: In-Context Dexterous Manipulation" width="1200" height="630" loading="lazy" style="width: 100%; height: auto; border-radius: 6px; border: 1px solid #eee;">
      </a>
    </div>
    <div style="flex: 1 1 260px; min-width: 0;">
      <h3 style="margin-top: 0; margin-bottom: 6px; font-size: 1.1em;">
        <a href="/projects/doin-it-right/" style="text-decoration: none; color: #2c3e50;">Doin' it Right</a>
      </h3>
      <p style="color: #666; font-size: 0.93em; line-height: 1.6; margin: 0;">In-context dexterous manipulation from a single numerical demonstration, with three-task comparisons and state-component ablations.</p>
    </div>
  </div>
</div>

<div style="border: 1px solid #e0e0e0; border-radius: 10px; padding: 20px 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); margin-top: 16px; margin-bottom: 32px;">
  <div style="display: flex; gap: 20px; align-items: flex-start; flex-wrap: wrap;">
    <div style="flex: 0 1 220px; max-width: 100%;">
      <a href="/projects/DexJiT/">
        <img src="/projects/DexJiT/assets/cover.png" alt="DexJiT: Dexterous Motion Generation" width="1200" height="630" loading="lazy" style="width: 100%; height: auto; border-radius: 6px; border: 1px solid #eee;">
      </a>
    </div>
    <div style="flex: 1 1 260px; min-width: 0;">
      <h3 style="margin-top: 0; margin-bottom: 6px; font-size: 1.1em;">
        <a href="/projects/DexJiT/" style="text-decoration: none; color: #2c3e50;">DexJiT: Dexterous Motion Generation</a>
      </h3>
      <p style="color: #666; font-size: 0.93em; line-height: 1.6; margin: 0;">DexJiT compares clean-motion (x), velocity (v), and noise (ε) prediction for dexterous motion generation.</p>
    </div>
  </div>
</div>

<div style="border: 1px solid #e0e0e0; border-radius: 10px; padding: 20px 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); margin-top: 16px;">

  <div style="display: flex; gap: 20px; align-items: flex-start; flex-wrap: wrap;">

    <div style="flex: 0 0 220px;">
      <a href="https://github.com/CyanHaze/Awesome-Dexterous-Hands" target="_blank">
        <img src="/projects/Awesome-Dexterous-Hands/cover.png" style="width: 100%; border-radius: 6px; border: 1px solid #eee;">
      </a>
    </div>
    
    <div style="flex: 1; min-width: 260px;">
      <h3 style="margin-top: 0; margin-bottom: 6px; font-size: 1.1em;">
        <a href="https://github.com/CyanHaze/Awesome-Dexterous-Hands" target="_blank" style="text-decoration: none; color: #2c3e50;">Awesome Dexterous Hands</a>
      </h3>
      <p style="color: #666; font-size: 0.93em; line-height: 1.6; margin: 0;">
        A curated list of dexterous robotic hands — design paradigms, actuation, sensing, and benchmark tasks.
      </p>
    </div>

  </div>

</div>
