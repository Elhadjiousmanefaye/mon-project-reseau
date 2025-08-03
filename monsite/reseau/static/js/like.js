<script>
  document.addEventListener("DOMContentLoaded", function () {
    const bouton = document.getElementById("like-button");
    if (bouton) {
      bouton.addEventListener("click", function () {
        const annonceId = bouton.dataset.annonceId;

        fetch(`/annonce/${annonceId}/like/`)
          .then(response => response.json())
          .then(data => {
            if (data.status === 'ok' || data.status === 'déjà liké') {
              document.getElementById("like-count").innerText = data.likes + " 👍";
            }
          })
          .catch(error => console.error('Erreur:', error));
      });
    }
  });
</script>