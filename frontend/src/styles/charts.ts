/** ECharts 通用视觉配置：与页面风格一致 */
export const chartBase = {
  textStyle: { color: "#5c6b7a", fontSize: 12 },
  grid: { left: 48, right: 24, top: 40, bottom: 32, containLabel: true },
};

/** 移动端图表：更紧凑的 grid、更小字号，避免拥挤 */
export const chartMobile = {
  textStyle: { color: "#5c6b7a", fontSize: 11 },
  grid: { left: 40, right: 16, top: 28, bottom: 36, containLabel: true },
};

/** 移动端横轴标签旋转时需更大 bottom，供旋转文字与图例使用 */
export const chartMobileGridWithRotatedLabel = {
  ...chartMobile,
  grid: { left: 40, right: 16, top: 28, bottom: 48, containLabel: true },
};

export const chartColors = ["#1677ff", "#52c41a", "#fa8c16", "#eb2f96", "#13c2c2", "#722ed1"];
