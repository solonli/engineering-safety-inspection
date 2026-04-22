import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAppStore = defineStore('app', () => {
  const sidebarCollapsed = ref(false)
  const currentSystemId = ref<number | null>(null)

  function toggleSidebar() {
    sidebarCollapsed.value = !sidebarCollapsed.value
  }

  function setCurrentSystemId(id: number | null) {
    currentSystemId.value = id
  }

  return {
    sidebarCollapsed,
    currentSystemId,
    toggleSidebar,
    setCurrentSystemId,
  }
})
