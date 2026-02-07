var lineData = {
    labels: {{ lineXData | tojson | safe }},
    datasets: [{
        label: 'Sentiment Confidence',
        data: {{ lineYData | tojson | safe }},
        fill: false,
        borderColor: 'rgb(75, 192, 192)',
        tension: 0.1
    }]
};

var lineCtx = document.getElementById("sentiment-line-plot").getContext('2d');
var lineChart = new Chart(lineCtx, {
    type: 'line',
    data: lineData,
    options: {
        scales: {
            y: {
                beginAtZero: true
            }
        }
    }
});
