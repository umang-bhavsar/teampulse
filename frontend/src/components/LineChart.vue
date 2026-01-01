<template>
  <div ref="chartEl" style="width: 100%; height: 300px"></div>
</template>

<script setup lang="ts">
import { onMounted, onBeforeUnmount, watch, ref } from "vue";
import * as echarts from "echarts";

const props = defineProps<{ points: Array<{ minute: string; event_type: string; count: number }> }>();
const chartEl = ref<HTMLDivElement | null>(null);
let chart: echarts.ECharts | null = null;

function buildSeries() {
  const grouped: Record<string, { minute: string; count: number }[]> = {};
  props.points.forEach((point) => {
    if (!grouped[point.event_type]) {
      grouped[point.event_type] = [];
    }
    grouped[point.event_type].push({ minute: point.minute, count: point.count });
  });

  return Object.entries(grouped).map(([name, values]) => ({
    name,
    type: "line",
    smooth: true,
    data: values.map((v) => [v.minute, v.count])
  }));
}

function renderChart() {
  if (!chartEl.value) return;
  if (!chart) {
    chart = echarts.init(chartEl.value);
  }
  chart.setOption({
    color: ["#ff7a59", "#5ce1e6", "#ffd86f", "#d0b3ff"],
    tooltip: {
      trigger: "axis"
    },
    grid: {
      left: 30,
      right: 20,
      top: 30,
      bottom: 30
    },
    xAxis: {
      type: "time",
      axisLabel: { color: "rgba(233, 238, 245, 0.6)" }
    },
    yAxis: {
      type: "value",
      axisLabel: { color: "rgba(233, 238, 245, 0.6)" },
      splitLine: { lineStyle: { color: "rgba(255, 255, 255, 0.08)" } }
    },
    series: buildSeries()
  });
}

onMounted(() => {
  renderChart();
  window.addEventListener("resize", renderChart);
});

watch(
  () => props.points,
  () => renderChart(),
  { deep: true }
);

onBeforeUnmount(() => {
  window.removeEventListener("resize", renderChart);
  chart?.dispose();
});
</script>
