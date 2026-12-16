# Pagine /category/<slug>/ e /tag/<slug>/, agli stessi indirizzi di WordPress.
# Gli slug vengono da _data/categorie.yml e _data/tag.yml (nome -> slug, generati dall'import):
# una categoria nuova scelta nel CMS senza voce lì non ha pagina, e tools/controlla.py lo segnala.
module Archivi
  class Pagina < Jekyll::PageWithoutAFile
    def initialize(site, dir, titolo, tipo, articoli)
      super(site, site.source, dir, "index.html")
      self.data["layout"] = "elenco"
      self.data["title"] = titolo
      self.data["tipo"] = tipo
      self.data["articoli"] = articoli
      self.data["sitemap"] = true
    end
  end

  class Generatore < Jekyll::Generator
    safe true
    priority :low

    def generate(site)
      [["categorie", "category", "Categoria", site.categories], ["tag", "tag", "Tag", site.tags]].each do |dati, base, tipo, indice|
        Array(site.data[dati]).each do |voce|
          articoli = Array(indice[voce["nome"]]).sort_by(&:date).reverse
          next if articoli.empty?
          site.pages << Pagina.new(site, "#{base}/#{voce['slug']}", voce["nome"], tipo, articoli)
        end
      end
    end
  end
end
