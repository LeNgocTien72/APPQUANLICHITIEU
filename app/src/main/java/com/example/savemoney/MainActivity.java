package com.example.savemoney;

import android.os.Bundle;
import android.widget.Button;
import android.widget.Toast;
import androidx.appcompat.app.AppCompatActivity;

public class MainActivity extends AppCompatActivity {

    private Button btnLogin;
    private Button btnRegister;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        //super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        // Ánh xạ nút
        btnLogin = (Button) findViewById(R.id.btnLogin);
        btnRegister = (Button) findViewById(R.id.btnRegister);

        // Xử lý khi bấm nút Đăng nhập
        btnLogin.setOnClickListener(v ->
                Toast.makeText(MainActivity.this, "Bạn đã chọn Đăng nhập", Toast.LENGTH_SHORT).show()
        );

        // Xử lý khi bấm nút Đăng ký
        btnRegister.setOnClickListener(v ->
                Toast.makeText(MainActivity.this, "Bạn đã chọn Đăng ký", Toast.LENGTH_SHORT).show()
        );
    }
}
