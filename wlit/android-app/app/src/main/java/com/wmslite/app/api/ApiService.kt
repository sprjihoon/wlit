package com.wmslite.app.api

import com.wmslite.app.model.*
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.*
import retrofit2.HttpException
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import java.io.IOException
import java.util.concurrent.TimeUnit

interface ApiInterface {
    @GET("orders/batches")
    suspend fun getBatches(): List<Batch>

    @GET("picking/list/{batchId}")
    suspend fun getPickingList(@Path("batchId") batchId: Int): List<PickingListItem>

    @POST("scan/")
    suspend fun scanProduct(@Body request: ScanRequest): ScanResponse
}

object ApiService {
    // 서버 URL 설정
    // 로컬 네트워크: http://192.168.1.11:8000/api/ (PC의 IP 주소)
    // 에뮬레이터: http://10.0.2.2:8000/api/ (로컬호스트)
    private const val BASE_URL = "http://10.0.2.2:8000/api/"  // 에뮬레이터용
    
    fun getBaseUrl(): String = BASE_URL

    private val okHttpClient = OkHttpClient.Builder()
        .connectTimeout(10, TimeUnit.SECONDS) // 연결 타임아웃 10초
        .readTimeout(30, TimeUnit.SECONDS) // 읽기 타임아웃 30초
        .writeTimeout(30, TimeUnit.SECONDS) // 쓰기 타임아웃 30초
        .addInterceptor(HttpLoggingInterceptor().apply {
            level = HttpLoggingInterceptor.Level.BODY // 디버깅용 로그
        })
        .build()

    private val retrofit = Retrofit.Builder()
        .baseUrl(BASE_URL)
        .client(okHttpClient)
        .addConverterFactory(GsonConverterFactory.create())
        .build()

    private val api = retrofit.create(ApiInterface::class.java)

    suspend fun getBatches(): List<Batch> {
        return try {
            api.getBatches()
        } catch (e: HttpException) {
            val errorBody = e.response()?.errorBody()?.string()
            throw IOException("서버 오류 (${e.code()}): ${errorBody ?: e.message()}")
        } catch (e: IOException) {
            throw IOException("네트워크 오류: ${e.message ?: "서버에 연결할 수 없습니다."}")
        } catch (e: Exception) {
            throw IOException("알 수 없는 오류: ${e.message}")
        }
    }
    
    suspend fun getPickingList(batchId: Int): List<PickingListItem> {
        return try {
            api.getPickingList(batchId)
        } catch (e: HttpException) {
            val errorBody = e.response()?.errorBody()?.string()
            throw IOException("서버 오류 (${e.code()}): ${errorBody ?: e.message()}")
        } catch (e: IOException) {
            throw IOException("네트워크 오류: ${e.message ?: "서버에 연결할 수 없습니다."}")
        } catch (e: Exception) {
            throw IOException("알 수 없는 오류: ${e.message}")
        }
    }
    
    suspend fun scanProduct(request: ScanRequest): ScanResponse {
        return try {
            api.scanProduct(request)
        } catch (e: HttpException) {
            // HTTP 오류 처리 - FastAPI의 detail 메시지 추출
            val errorBody = e.response()?.errorBody()?.string()
            val errorMessage = if (errorBody?.contains("\"detail\"") == true) {
                // JSON 파싱 시도
                try {
                    val json = com.google.gson.Gson().fromJson(errorBody, com.google.gson.JsonObject::class.java)
                    json.get("detail")?.asString ?: errorBody
                } catch (ex: Exception) {
                    errorBody
                }
            } else {
                errorBody ?: "스캔 실패: ${e.message()}"
            }
            throw IOException(errorMessage)
        } catch (e: IOException) {
            throw IOException("네트워크 오류: ${e.message}")
        }
    }
}
