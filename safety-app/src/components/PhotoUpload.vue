<template>
  <div class="photo-upload">
    <div class="photo-list">
      <div class="photo-item" v-for="(photo, index) in photos" :key="index">
        <div class="photo-preview">
          <img v-if="photo.url" :src="photo.url" alt="photo" />
          <div v-else class="photo-placeholder">&#128247;</div>
        </div>
        <div class="photo-remove" @click="removePhoto(index)">&times;</div>
      </div>
      <div class="photo-add" @click="addPhoto" v-if="photos.length < maxCount">
        <div class="add-icon">+</div>
        <div class="add-text">{{ photos.length }}/{{ maxCount }}</div>
      </div>
    </div>
    <input
      type="file"
      ref="fileInput"
      accept="image/*"
      capture="environment"
      style="display: none"
      @change="handleFileChange"
    />
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

interface Photo {
  url: string
  file?: File
}

const props = withDefaults(defineProps<{
  maxCount?: number
}>(), {
  maxCount: 6,
})

const emit = defineEmits<{
  'update:photos': [photos: Photo[]]
}>()

const photos = ref<Photo[]>([])
const fileInput = ref<HTMLInputElement | null>(null)

function addPhoto() {
  fileInput.value?.click()
}

function handleFileChange(e: Event) {
  const target = e.target as HTMLInputElement
  const file = target.files?.[0]
  if (!file) return

  const url = URL.createObjectURL(file)
  photos.value.push({ url, file })
  emit('update:photos', photos.value)
  target.value = ''
}

function removePhoto(index: number) {
  photos.value.splice(index, 1)
  emit('update:photos', photos.value)
}
</script>

<style scoped lang="scss">
.photo-upload {
  .photo-list {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  .photo-item {
    width: 80px;
    height: 80px;
    border-radius: 8px;
    overflow: hidden;
    position: relative;

    .photo-preview {
      width: 100%;
      height: 100%;
      background: #f5f5f5;
      display: flex;
      align-items: center;
      justify-content: center;

      img {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }

      .photo-placeholder {
        font-size: 28px;
      }
    }

    .photo-remove {
      position: absolute;
      top: 2px;
      right: 2px;
      width: 20px;
      height: 20px;
      background: rgba(0, 0, 0, 0.5);
      color: #fff;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 14px;
      cursor: pointer;
    }
  }

  .photo-add {
    width: 80px;
    height: 80px;
    border: 2px dashed #D9D9D9;
    border-radius: 8px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: border-color 0.2s;

    &:active {
      border-color: var(--primary);
    }

    .add-icon {
      font-size: 24px;
      color: #999;
      line-height: 1;
    }

    .add-text {
      font-size: 11px;
      color: #999;
      margin-top: 2px;
    }
  }
}
</style>
