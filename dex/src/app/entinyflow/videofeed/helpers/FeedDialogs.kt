package app.entinyflow.videofeed.helpers

import java.lang.reflect.Field

/**
 * Reflective access to host dialog objects.
 *
 * The dialog class changed across host versions (TLRPC.Dialog was replaced by a
 * generated TLGen_* type upstream), so the plugin must not link against it
 * directly. Fields are looked up by name on the runtime class hierarchy and
 * cached per class.
 */
object FeedDialogs {
    private val idFields = HashMap<Class<*>, Field>()
    private val topMessageFields = HashMap<Class<*>, Field>()

    private fun field(cls: Class<*>, name: String): Field {
        var c: Class<*>? = cls
        while (c != null) {
            try {
                val f = c.getDeclaredField(name)
                f.isAccessible = true
                return f
            } catch (e: NoSuchFieldException) {
                c = c.superclass
            }
        }
        throw NoSuchFieldException("$name on ${cls.name}")
    }

    @JvmStatic
    fun id(dialog: Any): Long {
        val f = idFields.getOrPut(dialog.javaClass) { field(dialog.javaClass, "id") }
        return f.getLong(dialog)
    }

    @JvmStatic
    fun topMessage(dialog: Any): Int {
        val f = topMessageFields.getOrPut(dialog.javaClass) { field(dialog.javaClass, "top_message") }
        return f.getInt(dialog)
    }
}
