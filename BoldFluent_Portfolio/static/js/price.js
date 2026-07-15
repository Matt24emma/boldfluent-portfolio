const quest = document.getElementById('quest');
const quest1 = document.getElementById('quest1');
const quest2 = document.getElementById('quest2');
const quest3 = document.getElementById('quest3');


const answer = document.querySelector('.answer');
const answer2 = document.querySelector('.answer2');
const answer3 = document.querySelector('.answer3');
const answer4 = document.querySelector('.answer4');


const holder = [quest, quest1, quest2, quest3];
const answers = [answer, answer2, answer3, answer4];

holder.forEach(function(item, index){

    item.addEventListener('click', function(){

        answers[index].classList.toggle('active');

    });

});


