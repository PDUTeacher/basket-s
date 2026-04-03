console.log('Start')

/* --- list ------------------------------------------------------------------------- */
let buttonAddPoints = document.querySelectorAll('[data-id-add]');

function pointsAddRemove(id, action) {
    fetch('/add_remove_points?id=' + id +'&action=' + action )
    .then(response => response.json())
    .then(data => {
        console.log('Success:', data);
        // document.getElementById('response').textContent = JSON.stringify(data, null, 2); 
    })
    .catch(error => {
        console.error('Error:', error);
        // document.getElementById('response').textContent = 'Error: ' + error;
    });
}

if (buttonAddPoints.length) {
    console.log(buttonAddPoints)

    buttonAddPoints.forEach((e)=>{
        console.log(e);
        e.onclick = function (params) {
            console.log(this.getAttribute('data-id-add'));
            pointsAddRemove(this.getAttribute('data-id-add'), 'add')
        }
    });
}

/* --- basket ------------------------------------------------------------------------- */
basketGoodsModalBuy.onclick = function (e) {
    let basketId = document.querySelector('[data-basket-id]').getAttribute('data-basket-id')
    let userId = document.querySelector('[data-user-id]').getAttribute('data-user-id')
    let goodsid = this.getAttribute('data-buy-goods-id');

    fetch('/add_goods?userid=' + userId + '&basketid=' + basketId +'&goodsid=' + goodsid)
    .then(response => response.json())
    .then(data => {
        console.log('Success:', data);
        if (data.result)
            location.reload();
    })
    .catch(error => {
        console.error('Error:', error);
    });    
}

const basketGoodsModal = document.getElementById('basketGoodsModal')
basketGoodsModal.addEventListener('show.bs.modal', event => {
    let modalBody = event.target.querySelector('.modal-body');
    modalBody.innerHTML = event.relatedTarget.innerHTML;
    event.target.querySelector('#basketGoodsModalBuy').setAttribute('data-buy-goods-id', event.relatedTarget.getAttribute('data-goods-id'));
});
