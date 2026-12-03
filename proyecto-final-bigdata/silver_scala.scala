// EJERCICIO 3: capa Silver con Dataset[T] en Scala (se lanza con spark-shell desde el notebook)
import org.apache.spark.sql.SparkSession
import org.apache.spark.sql.functions._
import java.sql.{Date, Timestamp}
import java.time.LocalDate
import spark.implicits._

spark.sparkContext.setLogLevel("ERROR")

case class CustomerRaw(
  customer_id: String,
  full_name: String,
  email: String,
  city: String,
  segment: String,
  age: Option[Long],
  signup_date: String,
  _ingestion_timestamp: java.sql.Timestamp,
  _source_file: String
)

case class CustomerSilver(
  customer_id: String,
  full_name: String,
  email: String,
  city: String,
  segment: String,
  age: Int,
  signup_date: java.sql.Date,
  processed_at: java.sql.Timestamp
)

case class OrderRaw(
  order_id: String,
  customer_id: String,
  order_date: String,
  product_category: String,
  quantity: Option[Long],
  unit_price: Option[Double],
  shipping_cost: Option[Double],
  carrier: String,
  delivery_status: String,
  promised_delivery_days: Option[Long],
  actual_delivery_days: Option[Long],
  _ingestion_timestamp: java.sql.Timestamp,
  _source_file: String
)

case class OrderSilver(
  order_id: String,
  customer_id: String,
  order_date: java.sql.Date,
  product_category: String,
  quantity: Int,
  unit_price: Double,
  shipping_cost: Double,
  gross_amount: Double,
  total_order_value: Double,
  carrier: String,
  delivery_status: String,
  promised_delivery_days: Int,
  actual_delivery_days: Int,
  delay_days: Int,
  is_on_time: Boolean,
  processed_at: java.sql.Timestamp
)

object SilverRules extends Serializable {

  private def notBlank(s: String): Boolean = s != null && s.trim.nonEmpty

  private def round2(v: Double): Double = BigDecimal(v).setScale(2, BigDecimal.RoundingMode.HALF_UP).toDouble

  private def now(): Timestamp = new Timestamp(System.currentTimeMillis())

  // quita tildes y espacios y pasa a mayúsculas: " vip " -> VIP, "Estándar" -> ESTANDAR
  private def normalize(s: String): String =
    java.text.Normalizer.normalize(s.trim, java.text.Normalizer.Form.NFD)
      .replaceAll("\\p{M}", "")
      .toUpperCase

  def normalizeSegment(segment: String): String =
    Option(segment).map(normalize) match {
      case Some("VIP")    => "VIP"
      case Some("BASICO") => "BASICO"
      case _              => "ESTANDAR" // ESTANDAR y los nulos
    }

  def isValidCustomer(c: CustomerRaw): Boolean = {
    notBlank(c.customer_id) && c.age.exists(a => a >= 18 && a <= 100)
  }

  def toCustomerSilver(c: CustomerRaw): CustomerSilver = {
    val email = Option(c.email).map(_.trim.toLowerCase).filter(_.contains("@")).orNull
    CustomerSilver(
      customer_id  = c.customer_id.trim,
      full_name    = Option(c.full_name).map(_.trim).orNull,
      email        = email,
      city         = Option(c.city).map(_.trim).orNull,
      segment      = normalizeSegment(c.segment),
      age          = c.age.get.toInt,
      signup_date  = Option(c.signup_date).map(Date.valueOf).orNull,
      processed_at = now()
    )
  }

  def isValidOrder(o: OrderRaw): Boolean = {
    notBlank(o.order_id) &&
    notBlank(o.customer_id) &&
    o.quantity.exists(_ > 0) &&
    o.unit_price.exists(_ > 0.0) &&
    o.promised_delivery_days.isDefined
  }

  def toOrderSilver(o: OrderRaw): OrderSilver = {
    val qty      = o.quantity.get.toInt
    val price    = o.unit_price.get
    val shipping = o.shipping_cost.getOrElse(0.0)
    val promised = o.promised_delivery_days.get.toInt
    val actual   = o.actual_delivery_days.map(_.toInt).getOrElse(promised) // imputación
    val gross    = round2(qty * price)
    OrderSilver(
      order_id               = o.order_id.trim,
      customer_id            = o.customer_id.trim,
      order_date             = Date.valueOf(o.order_date),
      product_category       = o.product_category,
      quantity               = qty,
      unit_price             = price,
      shipping_cost          = shipping,
      gross_amount           = gross,
      total_order_value      = round2(gross + shipping),
      carrier                = o.carrier,
      delivery_status        = normalize(o.delivery_status), // "delivered " -> DELIVERED
      promised_delivery_days = promised,
      actual_delivery_days   = actual,
      delay_days             = actual - promised,
      is_on_time             = actual <= promised,
      processed_at           = now()
    )
  }
}

println("Case classes y estructura SilverRules definidas.")

// lo metemos en un objeto porque si no el spark-shell se queda colgado
object SilverJob extends Serializable {
  def run(): Unit = {
    val silverPathBase = "file:///opt/datos/iberian/lakehouse/silver"

    val dsCustomersRaw = spark
      .table("iberian_logistics_db.bronze_customers")
      .as[CustomerRaw]

    val dsCustomersSilver: org.apache.spark.sql.Dataset[CustomerSilver] = dsCustomersRaw
      .filter(c => SilverRules.isValidCustomer(c))
      .dropDuplicates("customer_id")
      .map(c => SilverRules.toCustomerSilver(c))

    dsCustomersSilver.write
      .format("delta")
      .mode("overwrite")
      .option("path", s"$silverPathBase/customers")
      .saveAsTable("iberian_logistics_db.silver_customers")

    val dsOrdersRaw = spark
      .table("iberian_logistics_db.bronze_orders_shipments")
      .as[OrderRaw]

    val dsOrdersClean: org.apache.spark.sql.Dataset[OrderSilver] = dsOrdersRaw
      .filter(o => SilverRules.isValidOrder(o))
      .dropDuplicates("order_id")
      .map(o => SilverRules.toOrderSilver(o))

    val dsCustomersSilverSaved = spark.table("iberian_logistics_db.silver_customers").as[CustomerSilver]
    val dsOrdersSilverValid: org.apache.spark.sql.Dataset[OrderSilver] = dsOrdersClean
      .joinWith(dsCustomersSilverSaved, dsOrdersClean("customer_id") === dsCustomersSilverSaved("customer_id"), "inner")
      .map { case (order, _) => order }

    dsOrdersSilverValid.write
      .format("delta")
      .mode("overwrite")
      .option("path", s"$silverPathBase/orders_shipments")
      .saveAsTable("iberian_logistics_db.silver_orders_shipments")

    println(s"Total Clientes en Silver: ${spark.table("iberian_logistics_db.silver_customers").count()}")
    println(s"Total Pedidos Válidos en Silver: ${spark.table("iberian_logistics_db.silver_orders_shipments").count()}")
    println(s"Pedidos limpios antes de la integridad referencial: ${dsOrdersClean.count()}")
    spark.table("iberian_logistics_db.silver_customers").show(5, false)
    spark.table("iberian_logistics_db.silver_orders_shipments").show(5, false)
  }
}
