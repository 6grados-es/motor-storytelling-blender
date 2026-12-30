# Tus canciones

Deja aquí los `.mp3` que tengas permiso de usar y listo. Al montar cada vídeo el motor elige una, la que menos haya salido, y decide dónde entra y a qué volumen. Con una vale, con varias suena distinto cada vez. No viene ninguna porque las que llevan los vídeos de referencia son de sus autores.

- **Sin ninguna**, el vídeo sale igual, con la voz y los efectos. Puedes ponerle la música al publicarlo, dentro de Instagram.
- **Las que mejor van** son instrumentales, con fuerza y sin mucho bombo: cuerdas, piano, banda sonora. Que duren más que el vídeo.
- **Dónde buscar**: la biblioteca de audio de YouTube (en YouTube Studio), Pixabay Music o Free Music Archive. Mira siempre la licencia de cada una.

Si quieres decidir tú, crea aquí `canciones.json`, con el nombre del fichero sin `.mp3`:

```json
{"mi-cancion": {"entra": [12.5], "favorita": true, "estilo": "clásica"}}
```

`entra` es el segundo de la canción por el que se empieza, `favorita` hace que salga más a menudo. En el guion de un vídeo se pide una en concreto con `V.musica = {1: "mi-cancion"}`. Lo ya repartido queda apuntado en el `canciones.json` de la carpeta principal y manda sobre el guion: para cambiar la canción de un vídeo, se borra su línea ahí.
