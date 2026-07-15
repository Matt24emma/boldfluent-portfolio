console.log("labels:", labels);
console.log("visitorData:", visitorData);
console.log("is this y_label showing?", x_labels, " and this", y_data)
console.log("This is view labels=====", view_labels)
console.log("and this is view data ========", view_data)


console.log("This is device_label", device_label)
console.log("this is device_data", device_data)

console.log('this is not showing')
const ctx = document.getElementById('visitorChart');
const cts = document.getElementById('visitor')
const views = document.getElementById("views")

new Chart(ctx, {
    type: 'line',
    data: {
        labels: labels,        // from Django
        datasets: [{
            data: visitorData, // from Django
            borderColor: "#00f5d4",
            tension: 0.4,
            borderWidth: 3,
            pointRadius: 2,
            fill: true,
            backgroundColor: "rgba(0,245,212,0.1)"
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { display: false }
        },
        scales: {
            x: { display: false },
            y: { display: false }
        }
    }
});

new Chart(cts, {
    type: 'line',
    data: {
        labels: x_labels, 
        datasets: [{
            data: y_data,
            borderColor: "#00f5d4",
            tension: 0.4,
            borderWidth: 3,
            pointRadius: 2,
            fill: true,
            backgroundColor: "rgba(0,245,212,0.1)"
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {display: false}
        },
        scales: {
            x: {display: false},
            y: {display: false}
        }
    }
    
})

new Chart(views, {
    type: 'line',
    data: {
        labels: view_labels,
        datasets: [{
            data: view_data
        }]
    }
})

new Chart(device, {
    type: 'line', 
    data: {
        labels: device_label,
        datasets: device_data
    }
})