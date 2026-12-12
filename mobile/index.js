// index.js
import './polyfill'
import { registerWidgetTaskHandler } from 'react-native-android-widget'
import { widgetTaskHandler } from './src/widget/widget-task-handler'
import 'expo-router/entry'

registerWidgetTaskHandler(widgetTaskHandler)
