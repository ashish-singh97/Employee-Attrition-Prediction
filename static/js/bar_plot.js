var barData = {
    labels: {{ sentimentData.labels | tojson | safe }},
    datasets: [{
        label: 'Sentiment Distribution',
        data: {{ sentimentData.values | tojson | safe }},
        backgroundColor: 'rgba(75, 192, 192, 0.2)',
        borderColor: 'rgba(75, 192, 192, 1)',
        borderWidth: 1
    }]
};

var barCtx = document.getElementById("sentiment-bar-chart").getContext('2d');
var barChart = new Chart(barCtx, {
    type: 'bar',
    data: barData,
    options: {
        scales: {
            y: {
                beginAtZero: true
            }
        }
    }
});
