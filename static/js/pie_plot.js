var pieData = {
    labels: {{ sentimentData.labels | tojson | safe }},
    datasets: [{
        data: {{ sentimentData.values | tojson | safe }},
        backgroundColor: ['red', 'green', 'blue'],
    }]
};

var pieCtx = document.getElementById("sentiment-pie-chart").getContext('2d');
var pieChart = new Chart(pieCtx, {
    type: 'pie',
    data: pieData,
});
