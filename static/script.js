var fields = ["S0", "K", "T", "r", "sigma", "n_simulations"];
var timer = null;

function syncAndSchedule(name, fromSlider) {
  var slider = document.getElementById(name);
  var numBox = document.getElementById(name + "-num");
  if (fromSlider) {
    numBox.value = slider.value;
  } else {
    slider.value = numBox.value;
  }
  clearTimeout(timer);
  timer = setTimeout(recalc, 300);
}

fields.forEach(function(name) {
  document.getElementById(name).addEventListener("input", function() {
    syncAndSchedule(name, true);
  });
  document.getElementById(name + "-num").addEventListener("input", function() {
    syncAndSchedule(name, false);
  });
});

function recalc() {
  document.getElementById("status").textContent = "Calculating...";

  var payload = {};
  fields.forEach(function(name) {
    payload[name] = parseFloat(document.getElementById(name).value);
  });

  fetch("/calculate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  })
  .then(function(response) { return response.json(); })
  .then(function(data) {
    document.getElementById("bs-price").textContent = data.bs_price;
    document.getElementById("mc-price").textContent = data.mc_price;
    document.getElementById("difference").textContent = data.difference;
    document.getElementById("convergence-img").src = "data:image/png;base64," + data.convergence_img;
    document.getElementById("distribution-img").src = "data:image/png;base64," + data.distribution_img;
    document.getElementById("status").textContent = "";
  })
  .catch(function(err) {
    document.getElementById("status").textContent = "Error - check console";
    console.error(err);
  });
}