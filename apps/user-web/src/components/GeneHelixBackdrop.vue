<template>
  <!-- 基因双螺旋装饰：两条链（品牌红 / 青绿）+ 碱基对横档，纯矢量，无外部依赖 -->
  <svg class="gene-helix" viewBox="0 0 380 430" fill="none" aria-hidden="true" focusable="false">
    <defs>
      <linearGradient id="zkjy-strand-red" x1="0" y1="0" x2="0" y2="430" gradientUnits="userSpaceOnUse">
        <stop stop-color="#f0685c" />
        <stop offset="1" stop-color="#b32b20" />
      </linearGradient>
      <linearGradient id="zkjy-strand-teal" x1="0" y1="0" x2="0" y2="430" gradientUnits="userSpaceOnUse">
        <stop stop-color="#5eead4" />
        <stop offset="1" stop-color="#0f9b8e" />
      </linearGradient>
    </defs>

    <g class="gene-helix__rungs" stroke="#e8f6f4" stroke-width="2.2">
          <line x1="205.3" y1="-2.0" x2="174.7" y2="-2.0" stroke-opacity="0.16" />
          <line x1="236.0" y1="19.0" x2="144.0" y2="19.0" stroke-opacity="0.29" />
          <line x1="239.7" y1="40.0" x2="140.3" y2="40.0" stroke-opacity="0.31" />
          <line x1="214.3" y1="61.0" x2="165.7" y2="61.0" stroke-opacity="0.20" />
          <line x1="174.7" y1="82.0" x2="205.3" y2="82.0" stroke-opacity="0.16" />
          <line x1="144.0" y1="103.0" x2="236.0" y2="103.0" stroke-opacity="0.29" />
          <line x1="140.3" y1="124.0" x2="239.7" y2="124.0" stroke-opacity="0.31" />
          <line x1="165.7" y1="145.0" x2="214.3" y2="145.0" stroke-opacity="0.20" />
          <line x1="205.3" y1="166.0" x2="174.7" y2="166.0" stroke-opacity="0.16" />
          <line x1="236.0" y1="187.0" x2="144.0" y2="187.0" stroke-opacity="0.29" />
          <line x1="239.7" y1="208.0" x2="140.3" y2="208.0" stroke-opacity="0.31" />
          <line x1="214.3" y1="229.0" x2="165.7" y2="229.0" stroke-opacity="0.20" />
          <line x1="174.7" y1="250.0" x2="205.3" y2="250.0" stroke-opacity="0.16" />
          <line x1="144.0" y1="271.0" x2="236.0" y2="271.0" stroke-opacity="0.29" />
          <line x1="140.3" y1="292.0" x2="239.7" y2="292.0" stroke-opacity="0.31" />
          <line x1="165.7" y1="313.0" x2="214.3" y2="313.0" stroke-opacity="0.20" />
          <line x1="205.3" y1="334.0" x2="174.7" y2="334.0" stroke-opacity="0.16" />
          <line x1="236.0" y1="355.0" x2="144.0" y2="355.0" stroke-opacity="0.29" />
          <line x1="239.7" y1="376.0" x2="140.3" y2="376.0" stroke-opacity="0.31" />
          <line x1="214.3" y1="397.0" x2="165.7" y2="397.0" stroke-opacity="0.20" />
          <line x1="174.7" y1="418.0" x2="205.3" y2="418.0" stroke-opacity="0.16" />
    </g>

    <path d="M190.0,-10.0L201.6,-4.0L212.6,2.0L222.4,8.0L230.7,14.0L236.9,20.0L240.7,26.0L242.0,32.0L240.7,38.0L236.9,44.0L230.7,50.0L222.4,56.0L212.6,62.0L201.6,68.0L190.0,74.0L178.4,80.0L167.4,86.0L157.6,92.0L149.3,98.0L143.1,104.0L139.3,110.0L138.0,116.0L139.3,122.0L143.1,128.0L149.3,134.0L157.6,140.0L167.4,146.0L178.4,152.0L190.0,158.0L201.6,164.0L212.6,170.0L222.4,176.0L230.7,182.0L236.9,188.0L240.7,194.0L242.0,200.0L240.7,206.0L236.9,212.0L230.7,218.0L222.4,224.0L212.6,230.0L201.6,236.0L190.0,242.0L178.4,248.0L167.4,254.0L157.6,260.0L149.3,266.0L143.1,272.0L139.3,278.0L138.0,284.0L139.3,290.0L143.1,296.0L149.3,302.0L157.6,308.0L167.4,314.0L178.4,320.0L190.0,326.0L201.6,332.0L212.6,338.0L222.4,344.0L230.7,350.0L236.9,356.0L240.7,362.0L242.0,368.0L240.7,374.0L236.9,380.0L230.7,386.0L222.4,392.0L212.6,398.0L201.6,404.0L190.0,410.0L178.4,416.0L167.4,422.0L157.6,428.0" stroke="url(#zkjy-strand-red)" stroke-width="7" stroke-linecap="round" />
    <path d="M190.0,-10.0L178.4,-4.0L167.4,2.0L157.6,8.0L149.3,14.0L143.1,20.0L139.3,26.0L138.0,32.0L139.3,38.0L143.1,44.0L149.3,50.0L157.6,56.0L167.4,62.0L178.4,68.0L190.0,74.0L201.6,80.0L212.6,86.0L222.4,92.0L230.7,98.0L236.9,104.0L240.7,110.0L242.0,116.0L240.7,122.0L236.9,128.0L230.7,134.0L222.4,140.0L212.6,146.0L201.6,152.0L190.0,158.0L178.4,164.0L167.4,170.0L157.6,176.0L149.3,182.0L143.1,188.0L139.3,194.0L138.0,200.0L139.3,206.0L143.1,212.0L149.3,218.0L157.6,224.0L167.4,230.0L178.4,236.0L190.0,242.0L201.6,248.0L212.6,254.0L222.4,260.0L230.7,266.0L236.9,272.0L240.7,278.0L242.0,284.0L240.7,290.0L236.9,296.0L230.7,302.0L222.4,308.0L212.6,314.0L201.6,320.0L190.0,326.0L178.4,332.0L167.4,338.0L157.6,344.0L149.3,350.0L143.1,356.0L139.3,362.0L138.0,368.0L139.3,374.0L143.1,380.0L149.3,386.0L157.6,392.0L167.4,398.0L178.4,404.0L190.0,410.0L201.6,416.0L212.6,422.0L222.4,428.0" stroke="url(#zkjy-strand-teal)" stroke-width="7" stroke-linecap="round" />
  </svg>
</template>

<style scoped>
.gene-helix {
  width: 100%;
  height: 100%;
  display: block;
  opacity: 0.85;
  filter: drop-shadow(0 0 18px rgba(45, 212, 191, 0.18));
}

.gene-helix__rungs line {
  animation: zkjy-rung-breathe 6s ease-in-out infinite;
}

@keyframes zkjy-rung-breathe {
  0%, 100% { opacity: 0.55; }
  50% { opacity: 1; }
}

@media (prefers-reduced-motion: reduce) {
  .gene-helix__rungs line { animation: none; }
}
</style>
