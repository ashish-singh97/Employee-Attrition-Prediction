var tapeData = {
    labels: {{ sentimentData.labels | tojson | safe }},
    datasets: [{
        data: {{ sentimentData.values | tojson | safe }},
        backgroundColor: 'rgba(75, 192, 192, 0.2)',
        borderColor: 'rgba(75, 192, 192, 1)',
        borderWidth: 1
    }]
};

var tapeCtx = document.getElementById("sentiment-tape-diagram").getContext('2d');
var tapeChart = new Chart(tapeCtx, {
    type: 'horizontalBar',
    data: tapeData,
    options: {
        scales: {
            x: {
                beginAtZero: true
            }
        }
    }
});
