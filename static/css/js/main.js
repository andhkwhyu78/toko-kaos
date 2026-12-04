// Halaman pengiriman: hitung ongkir dan total secara langsung
const rp = n => "Rp" + n.toLocaleString("id-ID");
const form = document.getElementById("ship-form");
if (form) {
  const sel = document.getElementById("courier");
  const update = () => {
    const cost = +sel.selectedOptions[0].dataset.cost;
    document.getElementById("ship-cost").textContent = rp(cost);
    document.getElementById("grand").textContent = rp(+form.dataset.subtotal + cost);
  };
  sel.addEventListener("change", update);
  update();
}
// Halaman pembayaran: tampilkan panel sesuai metode + info rekening bank
const panels = document.querySelectorAll(".pay-panel");
if (panels.length) {
  const showPanel = () => {
    const m = document.querySelector("[name=method]:checked").value;
    panels.forEach(p => p.hidden = p.dataset.panel !== m);
  };
  const showBank = () => {
    const b = document.querySelector("[name=bank]:checked");
    document.getElementById("rek-no").textContent = b.dataset.no;
    document.getElementById("rek-name").textContent = "a.n. " + b.dataset.name;
  };
  document.querySelectorAll("[name=method]").forEach(r => r.addEventListener("change", showPanel));
  document.querySelectorAll("[name=bank]").forEach(r => r.addEventListener("change", showBank));
  showPanel(); showBank();
}